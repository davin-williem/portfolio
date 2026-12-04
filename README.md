# Portfolio monorepo

Five independent sites, each deployed as its own free Vercel project from this one repo.

| Folder | What it is | Live |
|---|---|---|
| `sites/portfolio` | One-page portfolio linking to everything below | https://davin-williem-portfolio.vercel.app |
| `sites/cafe` | Ember & Oat Café landing page (fictional) | https://ember-and-oat-cafe-swart.vercel.app |
| `sites/saas` | Flowboard SaaS landing page (fictional) | https://flowboard-saas-one.vercel.app |
| `sites/clinic` | Harbor Family Clinic landing page (fictional) | https://harbor-family-clinic.vercel.app |
| `sites/rag-demo` | DocChat: RAG chatbot over the clinic's PDF handbook | https://docchat-rag-demo.vercel.app |

All are Astro + Tailwind. DocChat adds a Python Vercel Function (LangChain + Groq, BM25 retrieval).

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
uv run --no-project --python 3.12 eval_retrieval.py   # currently hit@1 9/12, hit@4 11/12
```

## Deployment

Each folder is its own Vercel project, connected to this GitHub repo with **Root Directory** = `sites/<name>`. A push to `main` redeploys automatically. Each project's Ignored Build Step skips a site when its folder is unchanged since that project's last successful deploy (Vercel shows these as "Canceled"). It falls back to building when there's no previous deploy:

```sh
if [ -n "$VERCEL_GIT_PREVIOUS_SHA" ] && git cat-file -e "$VERCEL_GIT_PREVIOUS_SHA" 2>/dev/null; then git diff --quiet "$VERCEL_GIT_PREVIOUS_SHA" HEAD -- .; else exit 1; fi
```

Comparing against the last deploy rather than `HEAD^` matters when several commits are pushed at once.

Environment variables (Vercel → Project → Settings → Environment Variables):

| Project | Variable | Value |
|---|---|---|
| `docchat-rag-demo` | `GROQ_API_KEY` | your key from console.groq.com (secret, never committed) |
| `harbor-family-clinic` | `PUBLIC_DOCCHAT_URL` | `https://docchat-rag-demo.vercel.app` |

To retake the portfolio card screenshots from the live sites:

```powershell
powershell -File scripts\shots.ps1 -Clinic <url> -DocChat <url> -Cafe <url> -Saas <url>
```

## Chatbot design notes

- Ported from a local RAG app (FastAPI + ChromaDB + Ollama). Ollama can't run on free hosting, so the hosted version swaps in:
  - **LLM:** `openai/gpt-oss-120b` on Groq, through LangChain. Override it with the `GROQ_MODEL` env var. (Llama 3.3 70B was the first choice, but Groq retired it in August 2026.)
  - **Retrieval:** BM25 keyword ranking in pure Python, over a prebuilt JSON index of page-tagged chunks (11 chunks).
- **Why not embeddings:** the first version used fastembed (`bge-small`, ONNX) with NumPy cosine search. It retrieved well, but onnxruntime pushed the function to 261 MB, over Vercel's 225 MB limit. BM25 has no dependencies and starts instantly. The cost is paraphrases with no shared words. The retrieval check finds the right page in the top 4 for 11 of 12 questions; the miss is "someone else in the room during my exam" (the handbook says "chaperone").
- **Citations:** the model only cites `[N]`, and code maps N to a page number, so the pages shown can't be hallucinated.
- **Guards:** questions are capped at 500 characters, there's a best-effort per-IP limit (8 requests per minute), a 20 s LLM timeout, and friendly 429 errors when Groq's free tier is saturated.
