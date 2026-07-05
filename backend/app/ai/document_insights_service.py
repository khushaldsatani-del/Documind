import re
from app.ai.language_detector import detect_language


LANGUAGE_NAMES = {
    "en": "English",
    "de": "German",
    "gu": "Gujarati",
}


def count_words(text: str):
    return len(re.findall(r"\b\w+\b", text or ""))


def calculate_reading_time(word_count: int):
    minutes = max(1, round(word_count / 250))
    return f"{minutes} min"


def extract_basic_entities(text: str):
    text = text or ""

    emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)

    phone_numbers = re.findall(
        r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d+\)?[\s-]?){6,}",
        text,
    )

    urls = re.findall(r"https?://[^\s]+|www\.[^\s]+", text)

    dates = re.findall(
        r"\b(?:\d{1,2}[./-]\d{1,2}[./-]\d{2,4}|\d{4})\b",
        text,
    )

    technologies = []
    tech_keywords = [
        "Python", "JavaScript", "React", "Node.js", "FastAPI",
        "SQL", "PostgreSQL", "MongoDB", "Docker", "AWS",
        "HTML", "CSS", "Machine Learning", "AI", "API",
    ]

    text_lower = text.lower()

    for tech in tech_keywords:
        if tech.lower() in text_lower:
            technologies.append(tech)

    return {
        "emails": list(set(emails)),
        "phone_numbers": list(set(phone_numbers)),
        "urls": list(set(urls)),
        "dates": list(set(dates)),
        "technologies": list(set(technologies)),
    }


def generate_document_insights(document):
    text = document.full_text or ""

    word_count = count_words(text)
    character_count = len(text)
    paragraph_count = len([p for p in text.split("\n\n") if p.strip()])

    detected_language = detect_language(text[:1000])
    language_name = LANGUAGE_NAMES.get(detected_language, "English")

    entities = extract_basic_entities(text)

    return {
        "document_id": document.id,
        "title": document.title,
        "file_type": document.file_type,
        "file_size": document.file_size,
        "document_type": document.document_type,
        "language": language_name,
        "statistics": {
            "characters": character_count,
            "words": word_count,
            "paragraphs": paragraph_count,
            "reading_time": calculate_reading_time(word_count),
        },
        "entities": entities,
    }