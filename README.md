# Portfolio monorepo

Five independent sites, each deployed as its own free Vercel project from this one repo.

| Folder | What it is | Stack |
|---|---|---|
| `sites/portfolio` | One-page portfolio linking to everything below | Astro + Tailwind |
| `sites/cafe` | Ember & Oat Café landing page (fictional) | Astro + Tailwind |
| `sites/saas` | Flowboard SaaS landing page (fictional) | Astro + Tailwind |
| `sites/clinic` | Harbor Family Clinic landing page (fictional) | Astro + Tailwind |
| `sites/rag-demo` | DocChat: RAG chatbot over the clinic's PDF handbook | Astro UI + Python Vercel Function (LangChain, Groq, fastembed) |

## Run locally

Every site:

```powershell
cd sites/<name>
npm install
npm run dev
```

The chatbot also needs its Python API on port 8787, which the dev server proxies `/api/*` to:

```powershell
cd sites/rag-demo
copy .env.example .env    # then paste your free key from https://console.groq.com/keys
uv run --python 3.12 --with-requirements requirements.txt --env-file .env dev_api.py
# no key yet? add --fake-llm: real retrieval, canned answer
```

### Rebuild the chatbot's document/index

Only needed if you edit `sites/rag-demo/ingest/handbook.md`:

```powershell
cd sites/rag-demo/ingest
uv run --python 3.12 make_handbook.py   # writes the PDF to rag-demo/public and clinic/public
uv run --python 3.12 build_index.py     # writes rag-demo/data/chunks.json
cd ..
uv run --python 3.12 --with-requirements requirements.txt eval_retrieval.py   # expect hit@1 9/9
```

## Deploy (Vercel, free Hobby plan)

1. Push this repo to GitHub.
2. In Vercel: **Add New → Project → import the repo**. Repeat **5 times**, once per folder, each time setting:
   - **Root Directory**: `sites/<name>`
   - Framework preset: Astro (auto-detected)
3. For `sites/rag-demo` only, add the environment variable `GROQ_API_KEY` before the first deploy. Vercel picks up `api/ask.py`, `requirements.txt` and `vercel.json` automatically.
4. For `sites/clinic`, add `PUBLIC_DOCCHAT_URL` = the rag-demo URL, so "Ask the handbook" links to it.
5. Paste the 4 live URLs into `sites/portfolio/src/config.ts` (`url: ''` fields) and fill in the `TODO` personal details. Push, and the portfolio redeploys.
6. Optional: retake card screenshots from the live sites:
   ```powershell
   powershell -File scripts\shots.ps1 -Clinic <url> -DocChat <url> -Cafe <url> -Saas <url>
   ```

Tip: in each Vercel project, set **Settings → Git → Ignored Build Step** to `git diff --quiet HEAD^ HEAD -- .` so that a push only rebuilds the sites that changed.

## Chatbot design notes

- Ported from a local RAG app (FastAPI + ChromaDB + Ollama). Ollama can't run on free hosting, so the free-tier version swaps in:
  - **LLM:** Llama 3.3 70B on Groq, through LangChain. Override it with the `GROQ_MODEL` env var.
  - **Embeddings:** `BAAI/bge-small-en-v1.5` via fastembed (ONNX, no API key). Passages are embedded offline; queries are embedded at request time.
  - **Vector store:** a prebuilt JSON index (11 chunks) searched with a NumPy dot product.
- **Citations:** the model only cites `[N]`, and code maps N to a page number, so the pages shown can't be hallucinated.
- **Guards:** questions are capped at 500 characters, there's a best-effort per-IP limit (8 requests per minute), a 20 s LLM timeout, and friendly 429 errors when Groq's free tier is saturated.
- **Known trade-off:** the first request after the function goes idle downloads and loads the ONNX model (~67 MB into `/tmp`), which adds a few seconds of cold start. Measured dependency size for Linux/Python 3.12 is about 223 MB unzipped (onnxruntime alone is 72 MB). That is under Vercel's Python function limit, but not by much. If a deploy fails on size, switch retrieval to BM25 (pure Python) and keep the same index format.
