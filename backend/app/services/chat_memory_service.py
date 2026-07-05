from sqlalchemy.orm import Session

from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage


def create_chat_session(
    db: Session,
    user_id: int,
    document_id: int | None = None,
    title: str = "New Chat",
):
    session = ChatSession(
        user_id=user_id,
        document_id=document_id,
        title=title,
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return session


def get_chat_session(db: Session, session_id: int, user_id: int):
    return (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == user_id)
        .first()
    )


def add_chat_message(
    db: Session,
    session_id: int,
    role: str,
    content: str,
):
    message = ChatMessage(
        session_id=session_id,
        role=role,
        content=content,
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def get_recent_messages(
    db: Session,
    session_id: int,
    limit: int = 6,
):
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.desc())
        .limit(limit)
        .all()
    )

    return list(reversed(messages))


def format_chat_history_for_llm(messages):
    formatted_messages = []

    for message in messages:
        if message.role in ["user", "assistant"]:
            formatted_messages.append(
                {
                    "role": message.role,
                    "content": message.content,
                }
            )

    return formatted_messages


def get_user_chat_sessions(
    db: Session,
    user_id: int,
    document_id: int | None = None,
):
    query = db.query(ChatSession).filter(ChatSession.user_id == user_id)

    if document_id:
        query = query.filter(ChatSession.document_id == document_id)

    return query.order_by(ChatSession.created_at.desc()).all()


def get_session_messages(
    db: Session,
    session_id: int,
    user_id: int,
):
    session = get_chat_session(db, session_id, user_id)

    if not session:
        return None

    return (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )


def delete_chat_session(db: Session, session_id: int, user_id: int):
    session = get_chat_session(db, session_id, user_id)

    if not session:
        return False

    db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).delete()

    db.delete(session)
    db.commit()

    return True

def delete_chat_sessions_by_document(db: Session, document_id: int, user_id: int):
    sessions = (
        db.query(ChatSession)
        .filter(
            ChatSession.document_id == document_id,
            ChatSession.user_id == user_id,
        )
        .all()
    )

    for session in sessions:
        db.query(ChatMessage).filter(
            ChatMessage.session_id == session.id
        ).delete()

        db.delete(session)

    db.commit()