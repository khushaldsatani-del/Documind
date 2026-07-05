from sqlalchemy.orm import Session

from app.services.document_service import get_document_by_id
from app.services.llm_service import generate_answer
from app.ai.multilingual_query_service import prepare_query_for_search
from app.ai.multilingual_service import translate_answer_if_needed


def compare_multiple_text_documents(
    db: Session,
    user_id: int,
    document_ids: list[int],
    question: str,
):
    multilingual_data = prepare_query_for_search(question)
    user_language = multilingual_data["user_language"]

    context_parts = []
    sources = []

    for document_id in document_ids:
        document = get_document_by_id(
            db=db,
            document_id=document_id,
            owner_id=user_id,
        )

        if not document or not document.full_text:
            continue

        context_parts.append(
            f"""
Document ID: {document.id}
Document Title: {document.title}
Document Type: {document.file_type}

Content:
{document.full_text[:8000]}
"""
        )

        sources.append(
            {
                "document_id": document.id,
                "document_title": document.title,
                "chunk_index": None,
                "page_number": None,
                "preview": document.full_text[:300],
            }
        )

    if len(context_parts) < 2:
        answer = (
            "At least two readable text documents are required for "
            "multi-document comparison."
        )

        answer = translate_answer_if_needed(
            answer,
            user_language,
        )

        return {
            "answer": answer,
            "sources": sources,
            "language": user_language,
        }

    context = "\n\n--- DOCUMENT SEPARATOR ---\n\n".join(context_parts)

    answer = generate_answer(
        question=f"""
Compare the provided documents and answer the user's question.

User question:
{question}

Language rule:
- Final answer must be in this language code: {user_language}
- en = English
- de = German
- gu = Gujarati

Rules:
- Compare across ALL uploaded documents.
- Mention similarities.
- Mention differences.
- Mention improvements.
- Mention decreases.
- Use the document titles while comparing.
- Do NOT invent information.
- If information is missing, clearly state that.
""",
        context=context,
        max_tokens=1200,
    )

    answer = translate_answer_if_needed(
        answer,
        user_language,
    )

    return {
        "answer": answer,
        "sources": sources,
        "language": user_language,
    }