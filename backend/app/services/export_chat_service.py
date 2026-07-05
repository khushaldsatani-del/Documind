import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from docx import Document as DocxDocument

EXPORT_DIR = "generated_exports"
os.makedirs(EXPORT_DIR, exist_ok=True)


def clean_text(text: str | None):
    return text or ""


def export_chat_txt(session, messages):
    file_name = f"chat_session_{session.id}.txt"
    file_path = os.path.join(EXPORT_DIR, file_name)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write("DocuMind AI - Chat Export\n")
        f.write(f"Session: {session.title}\n")
        f.write(f"Generated: {datetime.now()}\n\n")

        for msg in messages:
            role = "You" if msg.role == "user" else "DocuMind AI"
            f.write(f"{role}:\n{clean_text(msg.content)}\n\n")

    return file_path, file_name


def export_chat_md(session, messages):
    file_name = f"chat_session_{session.id}.md"
    file_path = os.path.join(EXPORT_DIR, file_name)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write("# DocuMind AI - Chat Export\n\n")
        f.write(f"**Session:** {session.title}\n\n")
        f.write(f"**Generated:** {datetime.now()}\n\n---\n\n")

        for msg in messages:
            role = "You" if msg.role == "user" else "DocuMind AI"
            f.write(f"## {role}\n\n")
            f.write(f"{clean_text(msg.content)}\n\n---\n\n")

    return file_path, file_name


def export_chat_docx(session, messages):
    file_name = f"chat_session_{session.id}.docx"
    file_path = os.path.join(EXPORT_DIR, file_name)

    doc = DocxDocument()
    doc.add_heading("DocuMind AI - Chat Export", level=1)
    doc.add_paragraph(f"Session: {session.title}")
    doc.add_paragraph(f"Generated: {datetime.now()}")

    for msg in messages:
        role = "You" if msg.role == "user" else "DocuMind AI"
        doc.add_heading(role, level=2)
        doc.add_paragraph(clean_text(msg.content))

    doc.save(file_path)

    return file_path, file_name


def export_chat_pdf(session, messages):
    file_name = f"chat_session_{session.id}.pdf"
    file_path = os.path.join(EXPORT_DIR, file_name)

    c = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4
    y = height - 50

    def write_line(text, font="Helvetica", size=10):
        nonlocal y

        c.setFont(font, size)

        for line in str(text).split("\n"):
            if y < 60:
                c.showPage()
                y = height - 50
                c.setFont(font, size)

            c.drawString(50, y, line[:100])
            y -= 16

    write_line("DocuMind AI - Chat Export", "Helvetica-Bold", 16)
    write_line(f"Session: {session.title}")
    write_line(f"Generated: {datetime.now()}")
    write_line("-" * 90)

    for msg in messages:
        role = "You" if msg.role == "user" else "DocuMind AI"
        write_line(role, "Helvetica-Bold", 12)
        write_line(clean_text(msg.content))
        write_line("-" * 90)

    c.save()

    return file_path, file_name


def export_chat(session, messages, export_format: str):
    export_format = export_format.lower()

    if export_format == "pdf":
        return export_chat_pdf(session, messages)

    if export_format == "docx":
        return export_chat_docx(session, messages)

    if export_format == "md":
        return export_chat_md(session, messages)

    if export_format == "txt":
        return export_chat_txt(session, messages)

    raise ValueError("Unsupported export format")