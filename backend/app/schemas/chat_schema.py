from datetime import datetime
from pydantic import BaseModel


class DocumentChatRequest(BaseModel):
    question: str
    document_id: int | None = None
    document_ids: list[int] | None = None
    session_id: int | None = None


class DocumentChatResponse(BaseModel):
    answer: str
    sources: list[dict]
    session_id: int | None = None
    chart_path: str | None = None
    chart_url: str | None = None
    chart_id: int | None = None
    language: str | None = None
    citations: list[dict] | None = None

class ChatSessionResponse(BaseModel):
    id: int
    title: str
    document_id: int | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class ChatMessageResponse(BaseModel):
    id: int
    session_id: int
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True