from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.document_chunk import DocumentChunk


def create_document_record(
    db: Session,
    title: str,
    original_filename: str,
    file_path: str,
    file_type: str,
    file_size: int,
    owner_id: int,
    document_type: str | None = None,
    full_text: str | None = None
):
    document = Document(
        title=title,
        original_filename=original_filename,
        file_path=file_path,
        file_type=file_type,
        file_size=file_size,
        owner_id=owner_id,
        document_type=document_type,
        full_text=full_text,
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def get_user_documents(db: Session, owner_id: int):
    return db.query(Document).filter(Document.owner_id == owner_id).all()


def get_document_by_id(db: Session, document_id: int, owner_id: int):
    return (
        db.query(Document)
        .filter(Document.id == document_id, Document.owner_id == owner_id)
        .first()
    )


def get_document_by_id_only(db: Session, document_id: int):
    return db.query(Document).filter(Document.id == document_id).first()


def delete_document_record(db: Session, document: Document):
    db.delete(document)
    db.commit()

def create_document_chunks(db: Session, document_id: int, chunks: list[dict]):
    chunk_records = []

    for index, chunk in enumerate(chunks):
        chunk_record = DocumentChunk(
            document_id=document_id,
            chunk_index=index,
            content=chunk["content"],
            page_number=chunk.get("page_number"),
        )
        chunk_records.append(chunk_record)

    db.add_all(chunk_records)
    db.commit()

    return chunk_records

def search_document_chunks(db: Session, owner_id: int, query: str):
    return (
        db.query(DocumentChunk, Document)
        .join(Document, DocumentChunk.document_id == Document.id)
        .filter(Document.owner_id == owner_id)
        .filter(DocumentChunk.content.ilike(f"%{query}%"))
        .limit(10)
        .all()
    )


def delete_document_chunks(db: Session, document_id: int):
    db.query(DocumentChunk).filter(
        DocumentChunk.document_id == document_id
    ).delete()

    db.commit()