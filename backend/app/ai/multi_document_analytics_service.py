import pandas as pd
from sqlalchemy.orm import Session

from app.services.document_service import get_document_by_id
from app.ai.analytics_utils import load_document_as_dataframe
from app.ai.analytics_ai import explain_analytics_result
from app.ai.multilingual_query_service import prepare_query_for_search
from app.ai.multilingual_service import translate_answer_if_needed


def load_multiple_dataframes(
    db: Session,
    user_id: int,
    document_ids: list[int],
):
    datasets = []

    for document_id in document_ids:
        document = get_document_by_id(
            db=db,
            document_id=document_id,
            owner_id=user_id,
        )

        if not document:
            continue

        df = load_document_as_dataframe(
            document.file_path,
            document.file_type,
        )

        if df is None:
            continue

        datasets.append(
            {
                "document": document,
                "df": df,
            }
        )

    return datasets


def compare_multiple_documents(
    db: Session,
    user_id: int,
    document_ids: list[int],
    question: str,
):
    multilingual_data = prepare_query_for_search(question)
    user_language = multilingual_data["user_language"]

    datasets = load_multiple_dataframes(
        db=db,
        user_id=user_id,
        document_ids=document_ids,
    )

    if len(datasets) < 2:
        answer = "At least two CSV or Excel documents are required for multi-document analytics."
        answer = translate_answer_if_needed(answer, user_language)

        return {
            "answer": answer,
            "sources": [],
            "language": user_language,
        }

    context_parts = []

    sources = []

    for item in datasets:
        document = item["document"]
        df = item["df"]

        preview = df.head(20).to_markdown(index=False)

        context_parts.append(
            f"""
Document ID: {document.id}
Document Title: {document.title}
Columns: {list(df.columns)}
Rows: {len(df)}

Preview:
{preview}
"""
        )

        sources.append(
            {
                "document_id": document.id,
                "document_title": document.title,
                "chunk_index": None,
                "page_number": None,
                "preview": preview[:300],
            }
        )

    raw_context = "\n\n---\n\n".join(context_parts)

    answer = explain_analytics_result(
        question=f"""
Answer this multi-document analytics question.

User question:
{question}

Rules:
- Compare the uploaded datasets.
- Use only the provided data previews and metadata.
- Mention which document contains which information.
- If exact calculation is not possible from preview, clearly say that.
- Answer in language code: {user_language}.
""",
        raw_result=raw_context,
        document_title="Multiple documents",
    )

    answer = translate_answer_if_needed(answer, user_language)

    return {
        "answer": answer,
        "sources": sources,
        "language": user_language,
    }