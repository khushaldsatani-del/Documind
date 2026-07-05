from sqlalchemy.orm import Session

from app.ai.multi_document_service import analyze_multiple_documents


def route_multi_document_question(
    db: Session,
    user_id: int,
    document_ids: list[int],
    question: str,
    chat_messages: list[dict] | None = None,
):
    return analyze_multiple_documents(
        db=db,
        user_id=user_id,
        document_ids=document_ids,
        question=question,
        chat_messages=chat_messages,
    )