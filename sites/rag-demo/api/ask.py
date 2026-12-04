"""
POST /api/ask  {"question": "..."}  ->  {"answer": str, "sources": [...]}

Vercel Python function. Same RAG flow as the local app: retrieve top-k
chunks -> numbered context -> LLM cites by [N] -> code maps [N] back to
real page numbers. Only the infrastructure changed for free hosting:
Ollama -> Groq (via LangChain), and ChromaDB + embeddings -> BM25 keyword
search over a prebuilt JSON index, in pure Python.

Why BM25 and not embeddings: fastembed + onnxruntime retrieved just as well
on this handbook (9/9), but pushed the function bundle to 261 MB, over
Vercel's 225 MB limit. BM25 scores 9/9 on the same check with zero deps.
"""

import json
import math
import os
import re
import time
from collections import Counter, defaultdict, deque
from http.server import BaseHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = ROOT / "data" / "chunks.json"
# llama-3.3-70b-versatile was retired on Groq (Aug 2026); gpt-oss-120b is Groq's named replacement.
GROQ_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")
TOP_K = 4
MAX_QUESTION_CHARS = 500
RATE_LIMIT = 8          # requests ...
RATE_WINDOW_S = 60      # ... per IP per minute, per warm instance (best effort)

SYSTEM_PROMPT = """You are a document assistant. You answer questions using ONLY the \
numbered context snippets provided below.

Rules:
- Every factual claim in your answer must end with a citation marker like [1] or [2], \
referring to the snippet number it came from.
- If the answer isn't in the provided context, say so plainly. Do not guess or use \
outside knowledge.
- Keep answers concise and directly responsive to the question.
"""

# ── BM25 retrieval ──────────────────────────────────────────────────────────
STOPWORDS = set(
    """a about above after again all am an and any are as at be been before being below between both but by
    can could did do does doing down during each few for from further had has have having he her here hers him
    his how i if in into is it its itself just me more most my no nor not now of off on once only or other our
    ours out over own same she should so some such than that the their theirs them then there these they this
    those through to too under until up very was we were what when where which while who whom why will with
    would you your yours""".split()
)


def _stem(word: str) -> str:
    """Tiny suffix stripper: appointments -> appoint, booking -> book, results -> result."""
    for suffix in ("ations", "ation", "ments", "ment", "ings", "ing", "ies", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)] + ("y" if suffix == "ies" else "")
    return word


def _tokenize(text: str) -> list[str]:
    return [_stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS]


class BM25:
    def __init__(self, docs: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.tfs = [Counter(_tokenize(d)) for d in docs]
        self.lens = [sum(tf.values()) for tf in self.tfs]
        self.avg_len = sum(self.lens) / len(self.lens)
        df = Counter(term for tf in self.tfs for term in tf)
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}

    def scores(self, query: str) -> list[float]:
        terms = _tokenize(query)
        out = []
        for tf, length in zip(self.tfs, self.lens):
            s = 0.0
            for t in terms:
                if t in tf:
                    f = tf[t]
                    s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * length / self.avg_len))
            out.append(s)
        return out


# Loaded lazily and kept for the life of a warm function instance.
_index: dict | None = None
_bm25: BM25 | None = None
_llm = None
_hits_by_ip: dict[str, deque] = defaultdict(deque)


def _load_index():
    global _index, _bm25
    if _index is None:
        _index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        _bm25 = BM25([c["text"] for c in _index["chunks"]])


def _load_llm():
    global _llm
    if _llm is None:
        from langchain_groq import ChatGroq

        _llm = ChatGroq(model=GROQ_MODEL, temperature=0.1, timeout=20, max_retries=1)


def retrieve(question: str, top_k: int = TOP_K) -> list[dict]:
    _load_index()
    scores = _bm25.scores(question)
    order = sorted(range(len(scores)), key=lambda i: -scores[i])[:top_k]
    return [{**_index["chunks"][i], "score": scores[i]} for i in order]


def answer_question(question: str) -> dict:
    from langchain_core.messages import HumanMessage, SystemMessage

    hits = retrieve(question)
    _load_llm()
    context_block = "\n\n".join(
        f"[{i + 1}] (page {h['page']})\n{h['text']}" for i, h in enumerate(hits)
    )
    response = _llm.invoke(
        [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"Context:\n{context_block}\n\nQuestion: {question}"),
        ]
    )
    answer = response.content.strip()
    # gpt-oss sometimes cites as 【1】 or 【1†L3-L5】; normalise to [1] so mapping and the UI see it.
    answer = re.sub(r"【\s*(\d+)[^】]*】", r"[\1]", answer)

    # Citation mapping happens here, in code -- page numbers never come from the model.
    cited = {int(n) for n in re.findall(r"\[(\d+)\]", answer) if 1 <= int(n) <= len(hits)}
    sources = [
        {
            "label": i + 1,
            "page": h["page"],
            "relevance": round(h["score"], 3),
            "excerpt": h["text"][:240],
            "cited": (i + 1) in cited,
        }
        for i, h in enumerate(hits)
    ]
    return {"answer": answer, "sources": sources, "source_file": _index["source_file"]}


def _rate_limited(ip: str) -> bool:
    now = time.monotonic()
    q = _hits_by_ip[ip]
    while q and now - q[0] > RATE_WINDOW_S:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        return True
    q.append(now)
    return False


class handler(BaseHTTPRequestHandler):
    def _send(self, status: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self._send(200, {"ok": True, "usage": "POST {\"question\": \"...\"}"})

    def do_POST(self):
        ip = (self.headers.get("x-forwarded-for") or self.client_address[0]).split(",")[0].strip()
        if _rate_limited(ip):
            return self._send(429, {"error": "You're asking quickly! Please wait a minute and try again."})
        try:
            length = int(self.headers.get("Content-Length") or 0)
            data = json.loads(self.rfile.read(min(length, 10_000)) or b"{}")
            question = str(data.get("question", "")).strip()
        except (ValueError, json.JSONDecodeError):
            return self._send(400, {"error": "Send JSON like {\"question\": \"...\"}."})
        if not question:
            return self._send(400, {"error": "Please type a question."})
        if len(question) > MAX_QUESTION_CHARS:
            return self._send(400, {"error": f"Please keep questions under {MAX_QUESTION_CHARS} characters."})
        if not os.environ.get("GROQ_API_KEY"):
            return self._send(500, {"error": "Server is missing GROQ_API_KEY."})

        try:
            return self._send(200, answer_question(question))
        except Exception as exc:  # surface rate limits nicely, hide internals otherwise
            name = type(exc).__name__
            if "RateLimit" in name or "429" in str(exc):
                return self._send(429, {"error": "The free LLM tier is busy right now. Please try again in a minute."})
            if "Timeout" in name:
                return self._send(504, {"error": "The model took too long to answer. Please try again."})
            print(f"ask failed: {name}: {exc}")
            return self._send(500, {"error": "Something went wrong answering that. Please try again."})
