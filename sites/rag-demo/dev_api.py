"""
Local stand-in for the Vercel Python runtime: serves api/ask.py's handler on
http://localhost:8787. `npm run dev` proxies /api/* here (see astro.config.mjs).

Usage (from sites/rag-demo):
    uv run --with-requirements requirements.txt --env-file .env dev_api.py
    uv run --with-requirements requirements.txt dev_api.py --fake-llm   # no Groq key: real retrieval, canned answer
"""

import os
import sys
from http.server import ThreadingHTTPServer

if "--fake-llm" in sys.argv:
    os.environ.setdefault("GROQ_API_KEY", "fake")

from api import ask  # noqa: E402

if "--fake-llm" in sys.argv:

    class _FakeLLM:
        def invoke(self, messages):
            class R:
                content = "Local fake-LLM mode: the most relevant passage is snippet [1], with related detail in [2]."
            return R()

    ask._llm = _FakeLLM()  # _load_llm() then sees it's set and keeps it
    print("fake-llm mode: retrieval is real, answers are canned")

if __name__ == "__main__":
    print("RAG API on http://localhost:8787/api/ask")
    ThreadingHTTPServer(("127.0.0.1", 8787), ask.handler).serve_forever()
