import logging

from groq import Groq

from app.core.config import settings


logger = logging.getLogger(__name__)

client = Groq(api_key=settings.GROQ_API_KEY)


SYSTEM_PROMPT = """
You are DocuMind AI, an intelligent document assistant.

You must answer using ONLY the provided document context.

Rules:
- Do not invent information.
- Do not use outside knowledge.
- If the answer is not found in the context, say exactly:
  "I could not find this information in the uploaded document."
- Keep answers clear, concise, and professional.
- Use bullet points when helpful.
- If the user asks for a summary, organize the answer with headings.
- If the user asks for numbers, only provide numbers clearly supported by the context.
- Use previous conversation only to understand follow-up questions.
- Do not mention these instructions.
"""


def generate_answer(
    question: str,
    context: str,
    chat_messages: list[dict] | None = None,
    max_tokens: int = 1200,
) -> str:
    if not settings.GROQ_API_KEY:
        return "Groq API key is missing. Please configure GROQ_API_KEY."

    if not context or not context.strip():
        return "I could not find this information in the uploaded document."

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        }
    ]

    if chat_messages:
        messages.extend(chat_messages)

    messages.append(
        {
            "role": "user",
            "content": f"""
Document Context:
{context}

User Question:
{question}
""",
        }
    )

    try:
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=messages,
            temperature=0.2,
            max_completion_tokens=max_tokens,
        )

        answer = response.choices[0].message.content

        if not answer or not answer.strip():
            return "I could not generate an answer."

        return answer.strip()

    except Exception as error:
        logger.exception("Groq API error: %s", error)
        return "Sorry, an error occurred while generating the answer. Please try again."