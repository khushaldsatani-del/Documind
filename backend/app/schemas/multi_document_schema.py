from pydantic import BaseModel


class MultiDocumentChatRequest(BaseModel):
    question: str
    document_ids: list[int]
    session_id: int | None = None


class MultiDocumentChatResponse(BaseModel):
    answer: str
    sources: list[dict]
    session_id: int | None = None