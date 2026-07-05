import os
import shutil
from uuid import uuid4

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.document_schema import DocumentResponse

from app.ai.document_classifier import classify_document_type
from app.ai.suggestion_service import generate_document_suggestions
from app.ai.document_insights_service import generate_document_insights

from app.services.text_extraction_service import extract_text_with_pages
from app.services.chunk_service import split_pages_into_chunks

from app.services.vector_service import (
    add_chunks_to_vector_store,
    delete_document_vectors,
)

from app.services.document_service import (
    create_document_record,
    get_user_documents,
    get_document_by_id,
    delete_document_record,
    create_document_chunks,
    search_document_chunks,
    delete_document_chunks,
)

from app.services.chat_memory_service import delete_chat_sessions_by_document

# IMPORTANT: adjust this import if your model file/name is different
from app.models.generated_chart import GeneratedChart


router = APIRouter(prefix="/documents", tags=["Documents"])

UPLOAD_DIR = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "docx", "txt", "csv", "xlsx", "xls"}


def build_document_response(document):
    response = DocumentResponse.model_validate(document)
    response.suggestions = generate_document_suggestions(document)
    return response


def delete_generated_charts_by_document(db: Session, document_id: int):
    charts = (
        db.query(GeneratedChart)
        .filter(GeneratedChart.document_id == document_id)
        .all()
    )

    for chart in charts:
        chart_path = getattr(chart, "chart_path", None)

        if chart_path and os.path.exists(chart_path):
            os.remove(chart_path)

        db.delete(chart)

    db.commit()


@router.post("/upload", response_model=DocumentResponse)
def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    file_extension = file.filename.split(".")[-1].lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="File type not allowed")

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    unique_filename = f"{uuid4()}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    file_size = os.path.getsize(file_path)

    pages = extract_text_with_pages(file_path, file_extension)
    extracted_text = "\n\n".join(page["text"] for page in pages)

    document_type = classify_document_type(extracted_text[:3000])

    document = create_document_record(
        db=db,
        title=file.filename,
        original_filename=file.filename,
        file_path=file_path,
        file_type=file_extension,
        file_size=file_size,
        owner_id=current_user.id,
        document_type=document_type,
        full_text=extracted_text,
    )

    chunks = split_pages_into_chunks(pages)

    create_document_chunks(
        db=db,
        document_id=document.id,
        chunks=chunks,
    )

    add_chunks_to_vector_store(
        document_id=document.id,
        chunks=chunks,
        document_title=document.title,
    )

    print(
        f"Created {len(chunks)} chunks for document ID {document.id} "
        f"with type {document_type}"
    )

    return build_document_response(document)


@router.get("/", response_model=list[DocumentResponse])
def list_documents(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    documents = get_user_documents(
        db=db,
        owner_id=current_user.id,
    )

    return [build_document_response(document) for document in documents]


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = get_document_by_id(
        db=db,
        document_id=document_id,
        owner_id=current_user.id,
    )

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    delete_document_vectors(document.id)
    delete_document_chunks(db, document.id)

    delete_chat_sessions_by_document(
        db=db,
        document_id=document.id,
        user_id=current_user.id,
    )

    delete_generated_charts_by_document(
        db=db,
        document_id=document.id,
    )

    if document.file_path and os.path.exists(document.file_path):
        os.remove(document.file_path)

    delete_document_record(db, document)

    return None


@router.get("/search")
def search_documents(
    query: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    results = search_document_chunks(
        db=db,
        owner_id=current_user.id,
        query=query,
    )

    return [
        {
            "document_id": document.id,
            "document_title": document.title,
            "document_type": document.document_type,
            "chunk_id": chunk.id,
            "chunk_index": chunk.chunk_index,
            "content_preview": chunk.content[:500],
        }
        for chunk, document in results
    ]


@router.get("/{document_id}/insights")
def get_document_insights(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = get_document_by_id(
        db=db,
        document_id=document_id,
        owner_id=current_user.id,
    )

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    return generate_document_insights(document)