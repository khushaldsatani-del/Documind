def detect_intent(question: str) -> str:
    question = question.lower()

    metadata_keywords = [
        "title",
        "file name",
        "document name",
        "filename",
    ]

    detailed_summary_keywords = [
        "detailed summary",
        "all details",
        "explain in detail",
    ]

    summary_keywords = [
        "summary",
        "summarize",
        "overview",
    ]

    key_points_keywords = [
        "key points",
        "important points",
        "highlights",
    ]

    quiz_keywords = [
        "quiz",
        "mcq",
        "questions",
    ]

    flashcard_keywords = [
        "flashcard",
        "flashcards",
    ]

    translation_keywords = [
        "translate",
        "translation",
    ]

    analytics_keywords = [
        "how many",
        "count",
        "total",
        "number of",
        "highest",
        "lowest",
        "maximum",
        "minimum",
        "average",
        "mean",
        "median",
        "standard deviation",
        "sum",
        "compare",
        "trend",
        "increasing",
        "decreasing",
        "correlation",
        "relationship",
        "chart",
        "graph",
        "plot",
        "line chart",
        "bar chart",
        "pie chart",
        "scatter",
        "histogram",
        "above",
        "below",
        "greater than",
        "less than",
        "by region",
        "by year",
    ]

    if any(keyword in question for keyword in metadata_keywords):
        return "metadata_title"

    if any(keyword in question for keyword in detailed_summary_keywords):
        return "detailed_summary"

    if any(keyword in question for keyword in summary_keywords):
        return "summary"

    if any(keyword in question for keyword in key_points_keywords):
        return "key_points"

    if any(keyword in question for keyword in quiz_keywords):
        return "quiz"

    if any(keyword in question for keyword in flashcard_keywords):
        return "flashcards"

    if any(keyword in question for keyword in translation_keywords):
        return "translation"

    if any(keyword in question for keyword in analytics_keywords):
        return "analytics"

    return "rag_question"