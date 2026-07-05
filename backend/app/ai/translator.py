from app.services.llm_service import generate_answer


LANGUAGE_NAMES = {
    "en": "English",
    "de": "German",
    "gu": "Gujarati",
}


def translate_text(text: str, target_language: str):
    if not text or not text.strip():
        return text

    language_name = LANGUAGE_NAMES.get(target_language, "English")

    prompt = f"""
You are a translation engine.

Translate the text below into {language_name}.

Rules:
- Return ONLY the translated text.
- Do not explain.
- Do not repeat these instructions.
- Preserve the meaning.
"""

    return generate_answer(
        question=prompt,
        context=f"Text to translate:\n{text}",
        max_tokens=1000,
    )