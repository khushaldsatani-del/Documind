from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func

from app.core.database import Base
from sqlalchemy import Text

class Document(Base):
    __tablename__ = "documents"

    # Primary Key
    id = Column(Integer, primary_key=True, index=True)

    # Document Information
    title = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size = Column(Integer, nullable=False)

    # AI Metadata
    document_type = Column(String(100), nullable=True)
    full_text = Column(Text, nullable=True)
    # Owner
    owner_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # Timestamp
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )