"""
Offline ingestion: PDF -> page-tagged chunks -> data/chunks.json.

Replaces ChromaDB from the local app. For one fixed document (~11 chunks) the
serverless function builds a BM25 index from this file at cold start in
milliseconds: no database to host, nothing to keep warm.

Usage:  uv run build_index.py
"""

import json
from pathlib import Path

from pdf_processor import process_pdf

HERE = Path(__file__).parent
PDF = HERE.parent / "public" / "harbor-patient-handbook.pdf"
OUT = HERE.parent / "data" / "chunks.json"


def main():
    chunks = process_pdf(str(PDF), source_name=PDF.name)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(
        json.dumps(
            {
                "source_file": PDF.name,
                "chunks": [{"id": c.chunk_id, "page": c.page_number, "text": c.text} for c in chunks],
            },
            indent=1,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    pages = sorted({c.page_number for c in chunks})
    print(f"Indexed {len(chunks)} chunks from {len(pages)} pages -> {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
