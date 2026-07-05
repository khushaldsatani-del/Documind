from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.core.database import Base


class GeneratedChart(Base):
    __tablename__ = "generated_charts"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)

    question = Column(String(1000), nullable=False)
    chart_type = Column(String(50), nullable=True)

    chart_path = Column(String(500), nullable=False)
    chart_url = Column(String(500), nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())