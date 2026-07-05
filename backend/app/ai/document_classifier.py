import json
import logging

from groq import Groq

from app.core.config import settings

logger = logging.getLogger(__name__)
client = Groq(api_key=settings.GROQ_API_KEY)


DEFAULT_CLASSIFICATION = {
    "document_type": "general_document",
    "language": "unknown",
    "category": "general",
    "confidence": 0.0,
    "reason": "Classification failed or unavailable.",
}


def classify_document_type(text: str) -> str:
    result = classify_document_with_ai(text)
    return result.get("document_type", "general_document")


def classify_document_with_ai(text: str) -> dict:
    if not text or not text.strip():
        return DEFAULT_CLASSIFICATION

    sample_text = text[:4000]

    prompt = f"""
You are a document classification agent.

Classify the uploaded document.

Return JSON only.

Allowed document_type values:
- resume
- invoice
- contract
- research_paper
- report
- dataset_or_report
- academic_document
- bank_statement
- medical_document
- legal_document
- general_document

Return exactly this JSON format:
{{
  "document_type": "resume",
  "language": "English",
  "category": "Career",
  "confidence": 0.95,
  "reason": "Short reason"
}}

Rules:
- Do not invent information.
- Use only the document text.
- If unsure, use general_document.
- Return valid JSON only.

Document text:
{sample_text}
"""

    try:
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0,
            max_completion_tokens=300,
        )

        content = response.choices[0].message.content.strip()
        return json.loads(content)

    except Exception as error:
        logger.exception("Document classification error: %s", error)
        return DEFAULT_CLASSIFICATION