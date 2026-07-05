from sqlalchemy.orm import Session

from app.services.document_service import get_document_by_id


def get_user_documents_by_ids(
    db: Session,
    user_id: int,
    document_ids: list[int],
):
    documents = []

    for document_id in document_ids:
        document = get_document_by_id(
            db=db,
            document_id=document_id,
            owner_id=user_id,
        )

        if document:
            documents.append(document)

    return documents


def build_multi_document_context(documents, max_chars_per_document: int = 8000):
    context_parts = []
    sources = []

    for document in documents:
        text = document.full_text or ""

        context_parts.append(
            f"""
DOCUMENT ID: {document.id}
DOCUMENT TITLE: {document.title}
DOCUMENT TYPE: {document.document_type}

CONTENT:
{text[:max_chars_per_document]}
""".strip()
        )

        sources.append(
            {
                "document_id": document.id,
                "document_title": document.title,
                "document_type": document.document_type,
                "page_number": None,
                "chunk_index": None,
                "preview": text[:300],
            }
        )

    return "\n\n====================\n\n".join(context_parts), sources