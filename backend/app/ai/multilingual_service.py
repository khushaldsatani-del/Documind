from app.ai.language_detector import detect_language
from app.ai.translator import translate_text


def prepare_multilingual_question(question: str):
    user_language = detect_language(question)

    return {
        "question": question,
        "user_language": user_language,
    }


def translate_answer_if_needed(answer: str, target_language: str):
    if target_language == "en":
        return answer

    return translate_text(
        text=answer,
        target_language=target_language,
    )