from sqlalchemy.orm import Session

from app.ai.multi_document_context import (
    get_user_documents_by_ids,
    build_multi_document_context,
)
from app.ai.multi_document_prompts import build_multi_document_prompt
from app.services.llm_service import generate_answer


def analyze_multiple_documents(
    db: Session,
    user_id: int,
    document_ids: list[int],
    question: str,
    chat_messages: list[dict] | None = None,
):
    documents = get_user_documents_by_ids(
        db=db,
        user_id=user_id,
        document_ids=document_ids,
    )

    if not documents:
        return {
            "answer": "No valid documents found.",
            "sources": [],
        }

    if len(documents) < 2:
        return {
            "answer": "Please provide at least two valid documents for multi-document analysis.",
            "sources": [],
        }

    context, sources = build_multi_document_context(documents)

    prompt = build_multi_document_prompt(
        question=question,
        context=context,
    )

    answer = generate_answer(
        question=prompt,
        context=context,
        chat_messages=chat_messages,
        max_tokens=1500,
    )

    return {
        "answer": answer,
        "sources": sources,
    }