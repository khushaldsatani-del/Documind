from sqlalchemy.orm import Session

from app.services.document_service import get_document_by_id


def answer_metadata_question(
    db: Session,
    user_id: int,
    document_id: int,
    intent: str
):
    document = get_document_by_id(db, document_id, user_id)

    if not document:
        return {
            "answer": "Document not found.",
            "sources": []
        }

    if intent == "metadata_title":
        return {
            "answer": f"The title of this document is: {document.title}",
            "sources": [
                {
                    "document_id": document.id,
                    "chunk_index": None,
                    "preview": document.title
                }
            ]
        }

    return {
        "answer": "Metadata answer not available.",
        "sources": []
    }