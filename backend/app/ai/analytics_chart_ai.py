from app.services.llm_service import generate_answer


def explain_chart_result(
    question: str,
    chart_type: str,
    x_column: str | None,
    y_column: str,
    data_preview: str,
    document_title: str,
):
    context = f"""
Document title:
{document_title}

Chart type:
{chart_type}

X-axis:
{x_column}

Y-axis:
{y_column}

Data used:
{data_preview}
"""

    return generate_answer(
        question=f"""
Explain this generated chart clearly.

User question:
{question}

Rules:
- Do not invent numbers.
- Use only the provided chart metadata and data.
- Explain the trend or pattern.
- Keep it under 120 words.
""",
        context=context,
        max_tokens=300,
    )