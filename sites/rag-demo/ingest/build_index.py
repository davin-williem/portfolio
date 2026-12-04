"""
Offline ingestion: PDF -> chunks -> embeddings -> data/chunks.json.

Replaces ChromaDB from the local app: for one fixed document (~25 chunks) a
JSON file plus a numpy dot product is all the "vector DB" a serverless
function needs -- no database to host, nothing to keep warm.

Usage:  uv run build_index.py
"""

import json
from pathlib import Path

import numpy as np
from fastembed import TextEmbedding

from pdf_processor import process_pdf

HERE = Path(__file__).parent
PDF = HERE.parent / "public" / "harbor-patient-handbook.pdf"
OUT = HERE.parent / "data" / "chunks.json"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"  # must match api/ask.py


def main():
    chunks = process_pdf(str(PDF), source_name=PDF.name)
    model = TextEmbedding(EMBEDDING_MODEL)
    # bge models: passages are embedded as-is; queries get an instruction prefix at runtime
    vectors = np.array(list(model.passage_embed([c.text for c in chunks])), dtype=np.float32)
    vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "model": EMBEDDING_MODEL,
                "source_file": PDF.name,
                "chunks": [
                    {
                        "id": c.chunk_id,
                        "page": c.page_number,
                        "text": c.text,
                        "vector": [round(float(x), 5) for x in v],
                    }
                    for c, v in zip(chunks, vectors)
                ],
            }
        ),
        encoding="utf-8",
    )
    pages = sorted({c.page_number for c in chunks})
    print(f"Indexed {len(chunks)} chunks from {len(pages)} pages -> {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
