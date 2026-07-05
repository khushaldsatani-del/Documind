from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app.services.export_chat_service import export_chat

router = APIRouter(prefix="/exports", tags=["Exports"])


class ChatExportRequest(BaseModel):
    session_id: int
    format: str


@router.post("/chat")
def export_chat_endpoint(
    request: ChatExportRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    session = (
        db.query(ChatSession)
        .filter(
            ChatSession.id == request.session_id,
            ChatSession.user_id == current_user.id,
        )
        .first()
    )

    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")

    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )

    if not messages:
        raise HTTPException(status_code=400, detail="No messages found")

    try:
        file_path, file_name = export_chat(
            session=session,
            messages=messages,
            export_format=request.format,
        )
    except ValueError:
        raise HTTPException(status_code=400, detail="Unsupported export format")

    return FileResponse(
        path=file_path,
        filename=file_name,
        media_type="application/octet-stream",
    )