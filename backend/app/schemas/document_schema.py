from datetime import datetime
from pydantic import BaseModel, Field


class DocumentResponse(BaseModel):
    id: int
    title: str
    original_filename: str
    file_type: str
    file_size: int
    document_type: str | None = None
    suggestions: list[str] = Field(default_factory=list)
    created_at: datetime

    class Config:
        from_attributes = True