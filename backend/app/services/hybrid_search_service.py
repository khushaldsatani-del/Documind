from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.services.vector_service import search_similar_chunks_by_document


def keyword_search_chunks(
    db: Session,
    document_id: int,
    query: str,
    limit: int = 5,
):
    return (
        db.query(DocumentChunk)
        .join(Document, DocumentChunk.document_id == Document.id)
        .filter(DocumentChunk.document_id == document_id)
        .filter(DocumentChunk.content.ilike(f"%{query}%"))
        .limit(limit)
        .all()
    )


def hybrid_search(
    db: Session,
    document_id: int,
    query: str,
    vector_limit: int = 8,
    keyword_limit: int = 5,
):
    vector_results = search_similar_chunks_by_document(
        query=query,
        document_id=document_id,
        n_results=vector_limit,
    )

    keyword_results = keyword_search_chunks(
        db=db,
        document_id=document_id,
        query=query,
        limit=keyword_limit,
    )

    combined = []

    documents = vector_results.get("documents", [[]])[0]
    metadatas = vector_results.get("metadatas", [[]])[0]

    for text, metadata in zip(documents, metadatas):
        combined.append(
            {
                "content": text,
                "document_id": metadata.get("document_id"),
                "document_title": metadata.get("document_title"),
                "chunk_index": metadata.get("chunk_index"),
                "page_number": metadata.get("page_number"),
                "source": "vector",
            }
        )

    existing_indexes = {item["chunk_index"] for item in combined}

    for chunk in keyword_results:
        if chunk.chunk_index not in existing_indexes:
            combined.append(
                {
                    "content": chunk.content,
                    "document_id": chunk.document_id,
                    "document_title": None,
                    "chunk_index": chunk.chunk_index,
                    "page_number": chunk.page_number,
                    "source": "keyword",
                }
            )

    return combined[:10]