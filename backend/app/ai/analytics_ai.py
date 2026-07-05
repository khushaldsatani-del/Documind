from app.services.llm_service import generate_answer


def explain_analytics_result(
    question: str,
    raw_result: str,
    document_title: str,
):
    context = f"""
Document title:
{document_title}

Calculated analytics result:
{raw_result}
"""

    return generate_answer(
        question=f"""
Explain this analytics result clearly.

User question:
{question}

Rules:
- Do not change the calculated numbers.
- Keep the explanation short.
- Mention what the result means.
- Use simple professional language.
""",
        context=context,
        max_tokens=300,
    )