from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_current_user
from app.core.security import AuthenticatedUser
from app.db.supabase_client import get_supabase_client
from app.schemas.knowledge import (
    KnowledgeIndexRequest,
    KnowledgeIndexResponse,
    KnowledgeQueryRequest,
    KnowledgeQueryResponse,
)
from app.services.rag.pipeline import rag_pipeline

router = APIRouter(prefix="/api/knowledge", tags=["Knowledge Base (RAG)"])


@router.post("/index", response_model=KnowledgeIndexResponse, status_code=status.HTTP_201_CREATED)
def index_knowledge_document(
    payload: KnowledgeIndexRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    try:
        indexed = rag_pipeline.index_document(
            title=payload.title,
            source=payload.source,
            content=payload.content,
            version=payload.version,
            source_url=payload.source_url,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    db = get_supabase_client(use_service_role=True)
    doc_res = (
        db.table("knowledge_documents")
        .insert(
            {
                "id": indexed["document_id"],
                "title": payload.title,
                "source": payload.source,
                "version": payload.version,
                "source_url": payload.source_url,
                "chunk_count": indexed["chunk_count"],
            }
        )
        .execute()
    )
    record = doc_res.data[0] if doc_res.data else {}
    return KnowledgeIndexResponse(
        document_id=indexed["document_id"],
        title=indexed["title"],
        source=indexed["source"],
        chunk_count=indexed["chunk_count"],
        indexed_at=record.get("indexed_at"),
    )


@router.post("/query", response_model=KnowledgeQueryResponse)
def query_knowledge_base(
    payload: KnowledgeQueryRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    results = rag_pipeline.query(
        query_text=payload.query,
        top_k=payload.top_k,
        source_filter=payload.source_filter,
    )
    return KnowledgeQueryResponse(query=payload.query, results=results)
