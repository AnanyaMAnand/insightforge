from __future__ import annotations

from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from app.models.document import Document, DocumentChunk


def extract_document_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError("PDF support requires the pypdf package.") from exc
        reader = PdfReader(str(path))
        return "\n\n".join(
            (page.extract_text() or "").strip()
            for page in reader.pages
        )
    if suffix in {".txt", ".md", ".csv", ".tsv"}:
        encoding = "utf-8"
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            return path.read_text(encoding="latin1")
    raise ValueError("Unsupported document format.")


def semantic_chunks(text: str, chunk_size: int = 900, overlap: int = 120) -> list[str]:
    normalized = " ".join(text.split())
    if not normalized:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(normalized):
        end = min(len(normalized), start + chunk_size)
        chunk = normalized[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(normalized):
            break
        start = max(start + 1, end - overlap)
    return chunks


class RagService:
    def retrieve(
        self,
        db: Session,
        dataset_id: str,
        query: str,
        limit: int = 5,
        owner_id: str | None = None,
    ) -> list[dict]:
        chunks_query = db.query(DocumentChunk).join(
            Document, Document.id == DocumentChunk.document_id
        ).filter(DocumentChunk.dataset_id == dataset_id)
        if owner_id is not None:
            chunks_query = chunks_query.filter(Document.owner_id == owner_id)
        chunks = chunks_query.all()
        if not chunks:
            return []
        texts = [chunk.text for chunk in chunks]
        try:
            vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=10000)
            matrix = vectorizer.fit_transform([*texts, query])
            scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
        except ValueError:
            return []

        ranked = sorted(zip(chunks, scores), key=lambda pair: pair[1], reverse=True)
        return [
            {
                "chunk_id": chunk.id,
                "document_id": chunk.document_id,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
                "score": round(float(score), 4),
            }
            for chunk, score in ranked[:limit]
            if score > 0
        ]
