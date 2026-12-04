"""
PDF extraction and chunking -- adapted from the local RAG app (D:/Projects/rag).

Same key decision: page numbers are tracked PER CHUNK from the start, so a
citation can always be mapped back to the page a human sees in the viewer.
Chunks are smaller here (180 words vs 800) because the handbook pages are
short and topic-dense; smaller chunks give sharper retrieval.
"""

from dataclasses import dataclass

import fitz  # pymupdf


@dataclass
class Chunk:
    text: str
    page_number: int  # 1-indexed
    source_file: str
    chunk_id: str


FOOTER_PREFIX = "Harbor Family Clinic - Patient Handbook (fictional"


def extract_pages(pdf_path: str) -> list[tuple[int, str]]:
    doc = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        # drop the repeated page footer so it doesn't pollute every chunk
        lines = [
            ln for ln in page.get_text().splitlines()
            if not ln.startswith(FOOTER_PREFIX) and not ln.strip().startswith("Page ")
        ]
        text = "\n".join(lines).strip()
        if text:
            pages.append((i + 1, text))
    doc.close()
    return pages


def chunk_text(text: str, chunk_size: int = 180, overlap: int = 40) -> list[str]:
    """Word-based sliding window with overlap (sizes in words)."""
    words = text.split()
    if len(words) <= chunk_size:
        return [" ".join(words)]
    chunks, start = [], 0
    while start < len(words):
        end = start + chunk_size
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = end - overlap
    return chunks


def process_pdf(pdf_path: str, source_name: str) -> list[Chunk]:
    out: list[Chunk] = []
    for page_number, page_text in extract_pages(pdf_path):
        for i, piece in enumerate(chunk_text(page_text)):
            out.append(Chunk(piece, page_number, source_name, f"{source_name}::p{page_number}::c{i}"))
    return out
