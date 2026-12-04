# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

A monorepo of five **independent** Astro + Tailwind (v4, via `@tailwindcss/vite`) sites under `sites/`. Each has its own `package.json` and `node_modules`, and there is no root package or workspace tooling. Each folder is deployed as its own Vercel project:

| Folder | Vercel project | Live URL |
|---|---|---|
| `sites/portfolio` | `davin-williem-portfolio` | https://davin-williem-portfolio.vercel.app |
| `sites/cafe` | `ember-and-oat-cafe` | https://ember-and-oat-cafe-swart.vercel.app |
| `sites/saas` | `flowboard-saas` | https://flowboard-saas-one.vercel.app |
| `sites/clinic` | `harbor-family-clinic` | https://harbor-family-clinic.vercel.app |
| `sites/rag-demo` | `docchat-rag-demo` | https://docchat-rag-demo.vercel.app |

The businesses (Ember & Oat, Flowboard, Harbor Family Clinic) are fictional, and each site has its own visual identity on purpose. Don't extract a shared theme or component library.

## Commands

Run these from inside a site folder (`sites/<name>`):

```powershell
npm install
npm run dev        # astro dev
npm run build      # astro build: the only automated check for the Astro sites
npm run preview    # serve dist/
```

There is no linter and no JS test suite. `npm run build` passing, plus a browser check at desktop and 375px widths, is the verification bar.

`.claude/launch.json` defines preview servers for `rag-demo` (4324), `clinic` (4323) and `portfolio` (4325). The rag-demo, clinic and portfolio configs disable the Astro dev toolbar so screenshots stay clean.

### DocChat (`sites/rag-demo`) Python side

Python is run through `uv` (there's no system `python` on PATH):

```powershell
# local API on :8787; `npm run dev` proxies /api/* to it (vite proxy in astro.config.mjs)
uv run --python 3.12 --with-requirements requirements.txt --env-file .env dev_api.py
uv run --python 3.12 --with-requirements requirements.txt dev_api.py --fake-llm   # no key: real retrieval, canned answer

# retrieval regression check (no deps, no LLM): prints hit@1 / hit@4, currently 9/12 and 11/12
uv run --no-project --python 3.12 eval_retrieval.py
```

To add a case, append `(question, expected_page)` to `CASES` in `eval_retrieval.py`.

If `ingest/handbook.md` changes, regenerate both outputs from `sites/rag-demo/ingest`:

```powershell
uv run --python 3.12 make_handbook.py   # handbook.md -> PDF, written to rag-demo/public AND clinic/public
uv run --python 3.12 build_index.py     # PDF -> data/chunks.json
```

## DocChat architecture

The pipeline is split between an offline step and a runtime function.

- **Offline (`ingest/`, run by hand, output committed):** `handbook.md` uses `---pagebreak---` markers, so each handbook topic is exactly one PDF page. reportlab renders the PDF. `pdf_processor.py` (adapted from the user's local RAG app) extracts the text with PyMuPDF and tags every chunk with its page number. `build_index.py` writes `data/chunks.json` (id, page, text; no vectors).
- **Runtime (`api/ask.py`, a single Vercel Python function):**
  1. BM25 is built from `chunks.json` on cold start, in pure Python.
  2. It retrieves the top 4 chunks.
  3. It numbers them `[1]..[4]` in the prompt.
  4. Groq answers through LangChain (`ChatGroq`).
  5. Code maps each cited `[N]` back to that chunk's page. Page numbers are never taken from model output; that's the core design claim, so keep it.

  `vercel.json` adds `data/**` to the function bundle.

Constraints behind these choices:
- **Vercel's 225 MB Python function limit.** Embeddings (fastembed/onnxruntime) made the bundle 261 MB and the deploy failed, which is why retrieval is BM25. Keep `requirements.txt` to `langchain-core` and `langchain-groq`. Check bundle size before adding any heavy dependency.
- **Model:** the default is `openai/gpt-oss-120b`, overridable with the `GROQ_MODEL` env var. Groq retired `llama-3.3-70b-versatile` in Aug 2026. gpt-oss sometimes cites as `【1】`, so `answer_question` normalizes that to `[1]` before mapping; any model change needs that path re-tested.
- **Imports inside `api/`:** keep helper code in `ask.py` or use `_`-prefixed files. Every `.py` file in `api/` may be treated as its own function.
- **Guards in `ask.py`:** 500-character question cap, a best-effort per-IP limit (8/min per warm instance), a 20 s LLM timeout, and friendly 429/504 responses. A failure logs `ask failed: <exc>` to stdout; read it with `vercel logs --project docchat-rag-demo --scope davinwilliem7-6053`.

## Cross-site wiring

- **Clinic → chatbot:** the clinic's "Ask the handbook" link reads `PUBLIC_DOCCHAT_URL` (a Vercel env var on the clinic project).
- **One handbook PDF, two sites:** the clinic and DocChat both serve the same `harbor-patient-handbook.pdf`, generated once and copied by `make_handbook.py`. Keep the clinic page's facts (hours, fees, insurers, address) consistent with `handbook.md`.
- **Portfolio content:** all of it lives in `sites/portfolio/src/config.ts` (profile, skills, project cards with case notes and live URLs). `index.astro` only renders it. A card with `url: ''` shows "Deploying soon".
- **Card screenshots:** these live in `sites/portfolio/public/shots/*.png`. Regenerate them with headless Edge:
  ```powershell
  powershell -File scripts\shots.ps1 -Clinic <url> -DocChat <url> -Cafe <url> -Saas <url>
  ```
  Edge writes the PNGs asynchronously, so keep the target servers up until the files appear.
- **Open Graph images:** cafe and saas set Astro `site` from `SITE_URL` or `VERCEL_PROJECT_PRODUCTION_URL` for canonical/OG URLs, and each ships its own `public/og.png`. The cafe regenerates its image with `node og-image.mjs`.

## Deployment and git workflow

- **Pushing deploys.** Every push to `main` on github.com/davin-williem/portfolio deploys automatically. Each Vercel project has Root Directory `sites/<name>` and an Ignored Build Step that skips a site whose folder is unchanged since its last successful deploy (diffs against `VERCEL_GIT_PREVIOUS_SHA`; skipped builds show as "Canceled").
- **Environment-variable changes need a redeploy, and the ignored step would cancel it.** Clear `commandForIgnoringBuildStep`, run `vercel redeploy <url> --target production`, then restore the step.
- **Vercel CLI.** It's installed globally and signed in to scope `davinwilliem7-6053`. Project settings are managed with `vercel api /v9/projects/<name> -X PATCH --input <file.json>`; there's no local `.vercel/` link.
- **Commits.** Commit each finished, verified change as a focused commit, then push. The repo-local identity is `davin-williem` / `150762403+davin-williem@users.noreply.github.com`.
- **Line endings.** `.gitattributes` forces LF and marks `*.pdf`/`*.png` as binary. Don't remove that: the handbook PDF gets corrupted by CRLF conversion.

## Windows / PowerShell gotchas

- **Encoding.** Windows PowerShell 5.1's `Get-Content`/`Set-Content` round-trip garbles UTF-8 (em dashes, "é"). Edit source files with the Edit/Write tools, not PowerShell text replacement.
- **Commit messages.** Multi-line messages passed as a here-string argument become a pathspec. Write the message to a file and use `git commit -F <file>`.
