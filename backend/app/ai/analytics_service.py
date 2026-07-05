from sqlalchemy.orm import Session
import os
from app.services.document_service import get_document_by_id
from app.ai.analytics_agent_parser import parse_analytics_question_with_ai
from app.ai.analytics_executor import execute_analytics_plan
from app.ai.analytics_utils import load_document_as_dataframe
from app.ai.multilingual_query_service import prepare_query_for_search


def answer_analytics_question(
    db: Session,
    user_id: int,
    document_id: int,
    question: str,
):
    document = get_document_by_id(db, document_id, user_id)

    if not document:
        return {"answer": "Document not found.", "sources": []}

    if not os.path.exists(document.file_path):
        return {
            "answer": "The original uploaded file is missing from the server. Please upload this document again.",
            "sources": [],
            "chart_path": None,
            "chart_url": None,
            "chart_id": None,
        }

    df = load_document_as_dataframe(document.file_path, document.file_type)

    if df is None:
        return {
            "answer": "Analytics is currently supported for CSV and Excel files only.",
            "sources": [],
        }

    multilingual_data = prepare_query_for_search(question)

    user_language = multilingual_data["user_language"]
    search_query = multilingual_data["search_query"]

    plan = parse_analytics_question_with_ai(
        question=search_query,
        columns=[str(col) for col in df.columns],
    )

    plan["question"] = question
    plan["search_query"] = search_query
    plan["language"] = user_language
    plan["db"] = db
    plan["user_id"] = user_id

    result = execute_analytics_plan(
        df=df,
        document=document,
        plan=plan,
    )

    result["language"] = user_language

    return result