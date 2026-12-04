"""
POST /api/ask  {"question": "..."}  ->  {"answer": str, "sources": [...]}

Vercel Python function. Same RAG flow as the local app (D:/Projects/rag):
retrieve top-k chunks -> numbered context -> LLM cites by [N] -> code maps
[N] back to real page numbers. Only the infrastructure changed for free
hosting: Ollama -> Groq (LLM) + fastembed (local ONNX embeddings), and
ChromaDB -> a prebuilt JSON index searched with numpy.
"""

import json
import os
import re
import time
from collections import defaultdict, deque
from http.server import BaseHTTPRequestHandler
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
INDEX_PATH = ROOT / "data" / "chunks.json"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"  # must match ingest/build_index.py
GROQ_MODEL = os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")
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

# Loaded lazily and kept for the life of a warm function instance.
_index: dict | None = None
_matrix: np.ndarray | None = None
_embedder = None
_llm = None
_hits_by_ip: dict[str, deque] = defaultdict(deque)


def _load():
    global _index, _matrix, _embedder, _llm
    if _index is None:
        _index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        _matrix = np.array([c["vector"] for c in _index["chunks"]], dtype=np.float32)
    if _embedder is None:
        from fastembed import TextEmbedding

        cache = os.environ.get("FASTEMBED_CACHE", "/tmp/fastembed" if os.name != "nt" else None)
        _embedder = TextEmbedding(EMBEDDING_MODEL, cache_dir=cache)
    if _llm is None:
        from langchain_groq import ChatGroq

        _llm = ChatGroq(model=GROQ_MODEL, temperature=0.1, timeout=20, max_retries=1)


def retrieve(question: str, top_k: int = TOP_K) -> list[dict]:
    _load()
    q = np.array(next(iter(_embedder.query_embed([question]))), dtype=np.float32)
    q /= np.linalg.norm(q)
    scores = _matrix @ q  # vectors are pre-normalised, so dot product == cosine
    order = np.argsort(-scores)[:top_k]
    return [{**_index["chunks"][i], "score": float(scores[i])} for i in order]


def answer_question(question: str) -> dict:
    from langchain_core.messages import HumanMessage, SystemMessage

    hits = retrieve(question)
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
