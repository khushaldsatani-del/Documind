def generate_document_suggestions(document):
    file_type = (document.file_type or "").lower()
    document_type = (document.document_type or "").lower()

    suggestions = [
        "Summarize this document",
        "Extract key points",
        "Create a quiz from this document",
        "Create flashcards from this document",
        "Ask questions about this document",
    ]

    if file_type in ["csv", "xlsx", "xls"]:
        suggestions.extend(
            [
                "Show total values",
                "Find highest and lowest values",
                "Group data by category",
                "Generate a chart from this file",
                "Analyze trends in this data",
            ]
        )

    if file_type in ["pdf", "docx", "txt"]:
        suggestions.extend(
            [
                "Create a detailed summary",
                "Compare this document with another document",
                "Translate this document",
            ]
        )

    if "resume" in document_type or "cv" in document_type:
        suggestions.extend(
            [
                "Improve this CV",
                "Extract skills from this CV",
                "Write a job application using this CV",
            ]
        )

    return suggestions[:10]