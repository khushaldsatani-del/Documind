from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.chat_schema import (
    DocumentChatRequest,
    DocumentChatResponse,
    ChatSessionResponse,
    ChatMessageResponse,
)

from app.schemas.multi_document_schema import (
    MultiDocumentChatRequest,
    MultiDocumentChatResponse,
)

from app.ai.ai_router import route_document_question
from app.ai.multi_document_router import route_multi_document_question
from app.ai.multi_document_analytics_service import compare_multiple_documents
from app.ai.multi_document_rag_service import compare_multiple_text_documents

from app.services.document_service import get_document_by_id

from app.services.chat_memory_service import (
    create_chat_session,
    get_chat_session,
    add_chat_message,
    get_recent_messages,
    format_chat_history_for_llm,
    get_user_chat_sessions,
    get_session_messages,
    delete_chat_session,
)
from app.ai.citation_service import build_citations_from_sources
from fastapi.responses import StreamingResponse
from app.services.streaming_service import stream_llm_answer
from app.services.hybrid_search_service import hybrid_search
from app.services.reranker_service import rerank_chunks
from app.services.rag_service import build_context_from_hybrid_results
from app.ai.multilingual_query_service import prepare_query_for_search

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/document", response_model=DocumentChatResponse)
def chat_with_documents(
    request: DocumentChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    active_document_id = request.document_id

    if request.document_ids and len(request.document_ids) > 0:
        active_document_id = request.document_ids[0]

    if request.session_id:
        chat_session = get_chat_session(
            db=db,
            session_id=request.session_id,
            user_id=current_user.id,
        )

        if not chat_session:
            chat_session = create_chat_session(
                db=db,
                user_id=current_user.id,
                document_id=active_document_id,
                title=request.question[:80],
            )
    else:
        chat_session = create_chat_session(
            db=db,
            user_id=current_user.id,
            document_id=active_document_id,
            title=request.question[:80],
        )

    recent_messages = get_recent_messages(
        db=db,
        session_id=chat_session.id,
        limit=6,
    )

    chat_messages = format_chat_history_for_llm(recent_messages)

    if request.document_ids and len(request.document_ids) >= 2:
        documents = [
            get_document_by_id(
                db=db,
                document_id=document_id,
                owner_id=current_user.id,
            )
            for document_id in request.document_ids
        ]
        file_types = [
            document.file_type.lower()
            for document in documents
            if document is not None and document.file_type
        ]

        if len(file_types) < 2:
            result = {
                "answer": "At least two valid documents are required.",
                "sources": [],
            }

        elif all(file_type in ["csv", "xlsx", "xls"] for file_type in file_types):
            result = compare_multiple_documents(
                db=db,
                user_id=current_user.id,
                document_ids=request.document_ids,
                question=request.question,
            )

        else:
            result = compare_multiple_text_documents(
                db=db,
                user_id=current_user.id,
                document_ids=request.document_ids,
                question=request.question,
            )

    else:
        result = route_document_question(
            db=db,
            question=request.question,
            user_id=current_user.id,
            document_id=request.document_id,
            chat_messages=chat_messages,
        )

    add_chat_message(
        db=db,
        session_id=chat_session.id,
        role="user",
        content=request.question,
    )

    add_chat_message(
        db=db,
        session_id=chat_session.id,
        role="assistant",
        content=result["answer"],
    )
    result["citations"] = build_citations_from_sources(
        result.get("sources", [])
    )
    result["session_id"] = chat_session.id

    return result


@router.get("/sessions", response_model=list[ChatSessionResponse])
def list_chat_sessions(
    document_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_user_chat_sessions(
        db=db,
        user_id=current_user.id,
        document_id=document_id,
    )


@router.get("/sessions/{session_id}/messages", response_model=list[ChatMessageResponse])
def list_chat_messages(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    messages = get_session_messages(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
    )

    if messages is None:
        return []

    return messages


@router.delete("/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    deleted = delete_chat_session(
        db=db,
        session_id=session_id,
        user_id=current_user.id,
    )

    if not deleted:
        raise HTTPException(status_code=404, detail="Chat session not found")

    return None


@router.post("/multi-document", response_model=MultiDocumentChatResponse)
def chat_with_multiple_documents(
    request: MultiDocumentChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = route_multi_document_question(
        db=db,
        user_id=current_user.id,
        document_ids=request.document_ids,
        question=request.question,
        chat_messages=None,
    )

    result["session_id"] = request.session_id

    return result


@router.post("/document/stream")
def stream_chat_with_document(
    request: DocumentChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not request.document_id:
        raise HTTPException(
            status_code=400,
            detail="document_id is required for streaming chat",
        )

    multilingual_data = prepare_query_for_search(request.question)

    user_language = multilingual_data["user_language"]
    search_query = multilingual_data["search_query"]

    results = hybrid_search(
        db=db,
        document_id=request.document_id,
        query=search_query,
        vector_limit=15,
        keyword_limit=8,
    )

    reranked_results = rerank_chunks(
        query=search_query,
        chunks=results,
        top_k=5,
    )

    context, sources = build_context_from_hybrid_results(reranked_results)

    streaming_question = f"""
Answer the user's question using the provided context.

Language rule:
- Final answer must be in this language code: {user_language}
- en = English
- de = German
- gu = Gujarati

User question:
{request.question}
"""

    return StreamingResponse(
        stream_llm_answer(
            question=streaming_question,
            context=context,
        ),
        media_type="text/plain",
    )