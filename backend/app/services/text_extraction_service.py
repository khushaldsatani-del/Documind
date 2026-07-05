import pandas as pd
from pypdf import PdfReader
from docx import Document as DocxDocument

from app.utils.text_cleaner import clean_extracted_text


def extract_text_from_txt(file_path: str) -> str:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        text = file.read()

    return clean_extracted_text(text)


def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    text = ""

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = clean_extracted_text(page.extract_text() or "")
        text += f"\n\n--- Page {page_number} ---\n"
        text += page_text

    return clean_extracted_text(text)


def extract_text_from_docx(file_path: str) -> str:
    doc = DocxDocument(file_path)
    text = ""

    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"

    return clean_extracted_text(text)


def extract_text_from_csv(file_path: str) -> str:
    df = pd.read_csv(file_path)
    return clean_extracted_text(df.to_string(index=False))


def extract_text_from_excel(file_path: str) -> str:
    df = pd.read_excel(file_path)
    return clean_extracted_text(df.to_string(index=False))


def extract_text(file_path: str, file_type: str) -> str:
    file_type = file_type.lower()

    if file_type == "txt":
        return extract_text_from_txt(file_path)

    if file_type == "pdf":
        return extract_text_from_pdf(file_path)

    if file_type == "docx":
        return extract_text_from_docx(file_path)

    if file_type == "csv":
        return extract_text_from_csv(file_path)

    if file_type in ["xlsx", "xls"]:
        return extract_text_from_excel(file_path)

    raise ValueError(f"Unsupported file type: {file_type}")


def extract_text_with_pages(file_path: str, file_type: str):
    file_type = file_type.lower()

    if file_type == "pdf":
        reader = PdfReader(file_path)
        pages = []

        for page_number, page in enumerate(reader.pages, start=1):
            page_text = clean_extracted_text(page.extract_text() or "")

            if page_text.strip():
                pages.append(
                    {
                        "page_number": page_number,
                        "text": page_text,
                    }
                )

        return pages

    text = extract_text(file_path, file_type)

    return [
        {
            "page_number": None,
            "text": text,
        }
    ]