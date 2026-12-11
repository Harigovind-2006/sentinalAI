import uuid
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup
from pypdf import PdfReader

from app.core.config import get_settings
from app.schemas.knowledge import KnowledgeChunkResult

COLLECTION_NAME = "sentinelai_threat_intel"


def extract_text_from_file(file_path: Path) -> str:
    """Extract plain text from PDF, HTML, Markdown, or TXT files."""
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(str(file_path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix in (".html", ".htm"):
        html = file_path.read_text(encoding="utf-8", errors="replace")
        soup = BeautifulSoup(html, "html.parser")
        return soup.get_text(separator="\n")
    return file_path.read_text(encoding="utf-8", errors="replace")


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> List[str]:
    """Split text into overlapping character chunks aligned on whitespace when possible."""
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: List[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        if end < len(cleaned):
            space_idx = cleaned.rfind(" ", start, end)
            if space_idx > start + chunk_size // 2:
                end = space_idx
        chunks.append(cleaned[start:end].strip())
        if end >= len(cleaned):
            break
        start = max(end - overlap, start + 1)
    return [c for c in chunks if c]


@lru_cache
def _get_embedding_model():
    from sentence_transformers import SentenceTransformer

    settings = get_settings()
    return SentenceTransformer(settings.embedding_model)


@lru_cache
def _get_chroma_collection():
    import chromadb

    settings = get_settings()
    persist_dir = Path(settings.chroma_persist_dir)
    persist_dir.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(persist_dir))
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


class RAGPipeline:
    """Handles document indexing and semantic retrieval over ChromaDB."""

    def index_document(
        self,
        title: str,
        source: str,
        content: str,
        version: str = "1.0",
        source_url: str = "",
        document_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        doc_id = document_id or str(uuid.uuid4())
        chunks = chunk_text(content)
        if not chunks:
            raise ValueError("Document contains no indexable text.")

        model = _get_embedding_model()
        embeddings = model.encode(chunks, normalize_embeddings=True).tolist()

        ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [
            {
                "document_id": doc_id,
                "title": title,
                "source": source,
                "version": version,
                "source_url": source_url,
                "chunk_index": i,
            }
            for i in range(len(chunks))
        ]

        collection = _get_chroma_collection()
        collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        return {
            "document_id": doc_id,
            "title": title,
            "source": source,
            "chunk_count": len(chunks),
        }

    def query(
        self,
        query_text: str,
        top_k: int = 5,
        source_filter: Optional[str] = None,
    ) -> List[KnowledgeChunkResult]:
        collection = _get_chroma_collection()
        if collection.count() == 0:
            return []

        model = _get_embedding_model()
        query_embedding = model.encode([query_text], normalize_embeddings=True).tolist()

        where_clause = {"source": source_filter} if source_filter else None
        raw = collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k, collection.count()),
            where=where_clause,
        )

        results: List[KnowledgeChunkResult] = []
        ids = (raw.get("ids") or [[]])[0]
        docs = (raw.get("documents") or [[]])[0]
        metas = (raw.get("metadatas") or [[]])[0]
        distances = (raw.get("distances") or [[]])[0]

        for idx, chunk_id in enumerate(ids):
            meta = metas[idx] if idx < len(metas) and metas[idx] else {}
            dist = distances[idx] if idx < len(distances) else 1.0
            similarity = max(0.0, round(1.0 - float(dist), 4))
            results.append(
                KnowledgeChunkResult(
                    chunk_id=chunk_id,
                    text=docs[idx] if idx < len(docs) else "",
                    score=similarity,
                    title=str(meta.get("title", "")),
                    source=str(meta.get("source", "")),
                    version=str(meta.get("version", "")),
                    source_url=str(meta.get("source_url", "")),
                )
            )
        return results


rag_pipeline = RAGPipeline()
