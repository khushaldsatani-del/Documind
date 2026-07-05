import json
import logging
import re

from groq import Groq

from app.core.config import settings

logger = logging.getLogger(__name__)
client = Groq(api_key=settings.GROQ_API_KEY)

SUPPORTED_LANGUAGES = ["en", "de", "gu"]


def contains_gujarati(text: str) -> bool:
    return bool(re.search(r"[\u0A80-\u0AFF]", text))


def contains_german_chars_or_words(text: str) -> bool:
    text_lower = text.lower()

    german_words = [
        "der", "die", "das", "und", "ist", "nicht", "was",
        "wer", "wie", "wo", "warum", "worum", "dokument",
        "dieses", "erkläre", "erklären", "zusammenfassung",
    ]

    if any(char in text_lower for char in ["ä", "ö", "ü", "ß"]):
        return True

    return any(f" {word} " in f" {text_lower} " for word in german_words)


def detect_language(text: str) -> str:
    if not text or not text.strip():
        return "en"

    if contains_gujarati(text):
        return "gu"

    if contains_german_chars_or_words(text):
        return "de"

    prompt = f"""
Detect the language of the text.

Supported languages only:
- en = English
- de = German
- gu = Gujarati

Return JSON only:
{{"language":"en"}}

If unsupported or unclear, return en.

Text:
{text[:1000]}
"""

    try:
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_completion_tokens=50,
        )

        content = response.choices[0].message.content.strip()
        result = json.loads(content)

        language = result.get("language", "en")

        if language not in SUPPORTED_LANGUAGES:
            return "en"

        return language

    except Exception as error:
        logger.exception("Language detection failed: %s", error)
        return "en"