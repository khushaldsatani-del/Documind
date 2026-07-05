from groq import Groq

from app.core.config import settings


client = Groq(api_key=settings.GROQ_API_KEY)


def stream_llm_answer(
    question: str,
    context: str,
):
    prompt = f"""
Answer the user's question using the provided context.

User question:
{question}

Context:
{context}
"""

    stream = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        max_completion_tokens=1000,
        stream=True,
    )

    for chunk in stream:
        delta = chunk.choices[0].delta.content

        if delta:
            yield delta