from sqlalchemy.orm import Session

from app.ai.intent_service import detect_intent
from app.ai.metadata_service import answer_metadata_question
from app.services.rag_service import (
    answer_question_from_documents,
    summarize_document,
    detailed_summarize_document,
    extract_key_points,
    run_document_ai_task,
)
from app.ai.analytics_service import answer_analytics_question

def route_document_question(
    db: Session,
    user_id: int,
    question: str,
    document_id: int | None = None,
    chat_messages: list[dict] | None = None,
):
    intent = detect_intent(question)

    if intent == "metadata_title" and document_id:
        return answer_metadata_question(db, user_id, document_id, intent)

    if intent == "summary" and document_id:
        return summarize_document(db, user_id, document_id, chat_messages)

    if intent == "detailed_summary" and document_id:
        return detailed_summarize_document(db, user_id, document_id, chat_messages)

    if intent == "key_points" and document_id:
        return extract_key_points(db, user_id, document_id, chat_messages)
    
    if intent == "analytics" and document_id:
    
        return answer_analytics_question(
            db=db,
            user_id=user_id,
            document_id=document_id,
            question=question,
        )  
    
    if intent == "quiz" and document_id:
        return run_document_ai_task(
            db=db,
            user_id=user_id,
            document_id=document_id,
            search_query="important concepts facts questions",
            task_prompt="""
Create a quiz from this document.

Format:
1. Question
   A) Option
   B) Option
   C) Option
   D) Option
Answer: correct option
""",
            chat_messages=chat_messages,
        )

    if intent == "flashcards" and document_id:
        return run_document_ai_task(
            db=db,
            user_id=user_id,
            document_id=document_id,
            search_query="key terms definitions concepts",
            task_prompt="""
Create flashcards from this document.

Format:
Front: question or term
Back: answer or explanation
""",
            chat_messages=chat_messages,
        )

      

    return answer_question_from_documents(
        db=db,
        question=question,
        user_id=user_id,
        document_id=document_id,
        chat_messages=chat_messages,
    )