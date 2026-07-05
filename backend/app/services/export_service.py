import os
import re
from uuid import uuid4
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)


EXPORT_DIR = "exports"


def ensure_export_dir():
    os.makedirs(EXPORT_DIR, exist_ok=True)


def clean_text(text: str):
    if not text:
        return ""
    
    text = text.replace("■", "-")
    text = text.replace("■", "-")
    text = text.replace("▮", "-")
    text = text.replace("�", "-")
    text = text.replace("**", "")
    text = text.replace("__", "")
    text = text.replace("###", "")
    text = text.replace("##", "")
    text = text.replace("#", "")

    text = re.sub(r"\n\s*-\s*", "<br/>• ", text)
    text = re.sub(r"\n\s*\*\s*", "<br/>• ", text)
    text = text.replace("\n\n", "<br/><br/>")
    text = text.replace("\n", "<br/>")

    return text.strip()


def build_styles():
    styles = getSampleStyleSheet()

    return {
        "title": ParagraphStyle(
            "DocuMindTitle",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=24,
            leading=30,
            textColor=colors.HexColor("#0F172A"),
            alignment=1,
            spaceAfter=20,
        ),
        "subtitle": ParagraphStyle(
            "DocuMindSubtitle",
            parent=styles["Normal"],
            fontSize=11,
            leading=16,
            textColor=colors.HexColor("#64748B"),
            alignment=1,
            spaceAfter=30,
        ),
        "section": ParagraphStyle(
            "SectionHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#1E3A8A"),
            spaceBefore=12,
            spaceAfter=10,
        ),
        "meta": ParagraphStyle(
            "Meta",
            parent=styles["Normal"],
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#475569"),
        ),
        "role": ParagraphStyle(
            "Role",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10,
            textColor=colors.white,
        ),
        "message": ParagraphStyle(
            "Message",
            parent=styles["Normal"],
            fontSize=10,
            leading=15,
            textColor=colors.HexColor("#111827"),
        ),
        "footer": ParagraphStyle(
            "Footer",
            parent=styles["Normal"],
            fontSize=8,
            textColor=colors.HexColor("#94A3B8"),
            alignment=1,
        ),
    }


def add_header_footer(canvas, doc):
    canvas.saveState()

    width, height = A4

    canvas.setStrokeColor(colors.HexColor("#E5E7EB"))
    canvas.line(2 * cm, 1.5 * cm, width - 2 * cm, 1.5 * cm)

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(2 * cm, 1.1 * cm, "DocuMind AI")
    canvas.drawRightString(
        width - 2 * cm,
        1.1 * cm,
        f"Page {doc.page}",
    )

    canvas.restoreState()


def create_info_table(session, messages, styles):
    created_at = getattr(session, "created_at", None)

    if created_at:
        created_at = created_at.strftime("%d %b %Y, %H:%M")
    else:
        created_at = datetime.now().strftime("%d %b %Y, %H:%M")

    data = [
        ["Session ID", str(session.id)],
        ["Title", clean_text(session.title)],
        ["Generated At", created_at],
        ["Messages", str(len(messages))],
    ]

    table = Table(data, colWidths=[4 * cm, 11 * cm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EFF6FF")),
                ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#1E3A8A")),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )

    return table


def create_message_block(message, styles):
    role = message.role.upper()
    content = clean_text(message.content)

    role_color = (
        colors.HexColor("#2563EB")
        if role == "USER"
        else colors.HexColor("#0F172A")
    )

    role_table = Table(
        [[Paragraph(role, styles["role"])]],
        colWidths=[16 * cm],
    )

    role_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), role_color),
                ("BOX", (0, 0), (-1, -1), 0, role_color),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    message_table = Table(
        [[Paragraph(content, styles["message"])]],
        colWidths=[16 * cm],
    )

    message_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
                ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#E2E8F0")),
                ("LEFTPADDING", (0, 0), (-1, -1), 12),
                ("RIGHTPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )

    return [role_table, message_table, Spacer(1, 0.35 * cm)]


def export_chat_to_pdf(session, messages):
    ensure_export_dir()

    filename = f"chat_export_{uuid4()}.pdf"
    file_path = os.path.join(EXPORT_DIR, filename)

    doc = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )

    styles = build_styles()
    story = []

    story.append(Paragraph("DocuMind AI", styles["title"]))
    story.append(
        Paragraph(
            "Professional AI document assistant chat export",
            styles["subtitle"],
        )
    )

    story.append(create_info_table(session, messages, styles))
    story.append(Spacer(1, 1 * cm))

    story.append(Paragraph("Conversation", styles["section"]))

    for message in messages:
        story.extend(create_message_block(message, styles))

    story.append(Spacer(1, 0.6 * cm))
    story.append(Paragraph("End of Export", styles["footer"]))

    doc.build(
        story,
        onFirstPage=add_header_footer,
        onLaterPages=add_header_footer,
    )

    return file_path