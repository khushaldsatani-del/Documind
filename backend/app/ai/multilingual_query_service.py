from app.ai.language_detector import detect_language
from app.ai.translator import translate_text


def prepare_query_for_search(question: str):
    user_language = detect_language(question)

    if user_language == "en":
        search_query = question
    else:
        search_query = translate_text(
            text=question,
            target_language="en",
        )

    return {
        "original_question": question,
        "search_query": search_query,
        "user_language": user_language,
    }