from sqlalchemy.orm import Session

from app.services.vector_service import (
    search_similar_chunks,
    search_similar_chunks_by_document,
)
from app.services.llm_service import generate_answer
from app.services.document_service import get_document_by_id
from app.services.hybrid_search_service import hybrid_search
from app.services.reranker_service import rerank_chunks
from app.ai.multilingual_service import (
    prepare_multilingual_question,
    translate_answer_if_needed,
)
from app.ai.multilingual_query_service import prepare_query_for_search


def is_title_question(question: str) -> bool:
    question = question.lower()

    keywords = [
        "title",
        "document name",
        "file name",
        "filename",
        "name of document",
    ]

    return any(keyword in question for keyword in keywords)


def get_user_language_from_chat(
    chat_messages: list[dict] | None,
    default_text: str = "summary",
):
    if chat_messages:
        last_message = chat_messages[-1]

        if isinstance(last_message, dict):
            text = last_message.get("content", default_text)
        else:
            text = default_text
    else:
        text = default_text

    multilingual_data = prepare_multilingual_question(text)
    return multilingual_data["user_language"]


def build_context_from_results(results: dict) -> tuple[str, list[dict]]:
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    context_parts = []
    sources = []

    for text, metadata in zip(documents, metadatas):
        context_parts.append(text)

        sources.append(
            {
                "document_id": metadata.get("document_id"),
                "document_title": metadata.get("document_title"),
                "chunk_index": metadata.get("chunk_index"),
                "page_number": metadata.get("page_number"),
                "preview": text[:200],
            }
        )

    return "\n\n---\n\n".join(context_parts), sources


def build_context_from_hybrid_results(
    results: list[dict],
) -> tuple[str, list[dict]]:
    context_parts = []
    sources = []

    for item in results:
        text = item["content"]
        context_parts.append(text)

        sources.append(
            {
                "document_id": item.get("document_id"),
                "document_title": item.get("document_title"),
                "chunk_index": item.get("chunk_index"),
                "page_number": item.get("page_number"),
                "source": item.get("source"),
                "preview": text[:200],
            }
        )

    return "\n\n---\n\n".join(context_parts), sources


def answer_question_from_documents(
    db: Session,
    question: str,
    user_id: int,
    document_id: int | None = None,
    chat_messages: list[dict] | None = None,
):
    multilingual_data = prepare_query_for_search(question)

    user_language = multilingual_data["user_language"]
    search_query = multilingual_data["search_query"]

    if document_id and is_title_question(question):
        document = get_document_by_id(db, document_id, user_id)

        if not document:
            answer = translate_answer_if_needed("Document not found.", user_language)

            return {
                "answer": answer,
                "sources": [],
                "language": user_language,
            }

        answer = f"The title of this document is: {document.title}"
        answer = translate_answer_if_needed(answer, user_language)

        return {
            "answer": answer,
            "sources": [
                {
                    "document_id": document.id,
                    "chunk_index": None,
                    "page_number": None,
                    "preview": document.title,
                }
            ],
            "language": user_language,
        }

    if document_id:
        results = hybrid_search(
            db=db,
            document_id=document_id,
            query=search_query,
            vector_limit=15,
            keyword_limit=8,
        )

        reranked_results = rerank_chunks(
            query=search_query,
            chunks=results,
            top_k=5,
        )

        context, sources = build_context_from_hybrid_results(reranked_results)

    else:
        results = search_similar_chunks(
            query=search_query,
            n_results=5,
        )

        context, sources = build_context_from_results(results)

    answer = generate_answer(
        question=f"""
Answer the user's question using the provided context.

Important language rule:
- The final answer must be in this language code: {user_language}
- en = English
- de = German
- gu = Gujarati

User question:
{question}
""",
        context=context,
        chat_messages=chat_messages,
        max_tokens=900,
    )

    answer = translate_answer_if_needed(
        answer=answer,
        target_language=user_language,
    )

    return {
        "answer": answer,
        "sources": sources,
        "language": user_language,
    }


def summarize_document(
    db: Session,
    user_id: int,
    document_id: int,
    chat_messages: list[dict] | None = None,
):
    document = get_document_by_id(db, document_id, user_id)

    if not document:
        return {
            "answer": "Document not found.",
            "sources": [],
        }

    if not document.full_text:
        return {
            "answer": "No extracted text found for this document.",
            "sources": [],
        }

    user_language = get_user_language_from_chat(chat_messages, "summary")

    answer = generate_answer(
    question=f"""
You are an expert document analyst.

Generate a PROFESSIONAL, DETAILED and WELL-STRUCTURED summary.

Language rule:
- Final answer must be in this language code: {user_language}
- en = English
- de = German
- gu = Gujarati

VERY IMPORTANT:

The summary must NOT be a single paragraph.

Use proper markdown headings.

Choose the structure according to the document type.

------------------------------------------------
IF THE DOCUMENT IS A DATASET (CSV / Excel)
------------------------------------------------

Generate:

# Detailed Summary

## Document Overview

Explain what the dataset contains.

## Dataset Information

- Total records
- Years covered
- Regions
- Number of columns
- Important variables

## Main Columns

Explain each important column.

## Overall Findings

Calculate totals whenever possible.

Mention:

- Total accidents
- Total sales
- Total revenue
- Total profit

(or whatever matches the dataset)

## Year-by-Year Analysis

For every year explain:

- important numbers
- increase/decrease
- observations

## Region Comparison

Compare regions if available.

## Trends

Explain visible trends.

## Key Conclusions

Write 5-10 bullet points.

## Final Summary

Write a concluding paragraph.

------------------------------------------------
IF THE DOCUMENT IS A REPORT
------------------------------------------------

Generate:

# Executive Summary

## Purpose

## Main Sections

## Important Findings

## Statistics

## Recommendations

## Conclusion

------------------------------------------------
IF THE DOCUMENT IS A CV
------------------------------------------------

Generate:

# Candidate Summary

## Personal Profile

## Education

## Technical Skills

## Work Experience

## Projects

## Strengths

## Career Objective

## Overall Assessment

------------------------------------------------
GENERAL RULES

- Use headings.
- Use bullet points.
- Use numbered lists where appropriate.
- Explain numbers.
- Compare values.
- Mention trends.
- Write 400-1000 words if enough information exists.
- Never return one single paragraph.
""",
    context=document.full_text,
    chat_messages=chat_messages,
    max_tokens=2200,
)
    answer = translate_answer_if_needed(answer, user_language)

    return {
        "answer": answer,
        "sources": [
            {
                "document_id": document.id,
                "chunk_index": None,
                "page_number": None,
                "preview": document.full_text[:300],
            }
        ],
        "language": user_language, 
    }


def detailed_summarize_document(
    db: Session,
    user_id: int,
    document_id: int,
    chat_messages: list[dict] | None = None,
):
    document = get_document_by_id(db, document_id, user_id)

    if not document:
        return {
            "answer": "Document not found.",
            "sources": [],
        }

    if not document.full_text:
        return {
            "answer": "No extracted text found for this document.",
            "sources": [],
        }

    user_language = get_user_language_from_chat(chat_messages, "detailed summary")

    answer = generate_answer(
    question=f"""
You are an expert document analyst.

Generate a PROFESSIONAL, DETAILED and WELL-STRUCTURED summary.

Language rule:
- Final answer must be in this language code: {user_language}
- en = English
- de = German
- gu = Gujarati

VERY IMPORTANT:

The summary must NOT be a single paragraph.

Use proper markdown headings.

Choose the structure according to the document type.

------------------------------------------------
IF THE DOCUMENT IS A DATASET (CSV / Excel)
------------------------------------------------

Generate:

# Detailed Summary

## Document Overview

Explain what the dataset contains.

## Dataset Information

- Total records
- Years covered
- Regions
- Number of columns
- Important variables

## Main Columns

Explain each important column.

## Overall Findings

Calculate totals whenever possible.

Mention:

- Total accidents
- Total sales
- Total revenue
- Total profit

(or whatever matches the dataset)

## Year-by-Year Analysis

For every year explain:

- important numbers
- increase/decrease
- observations

## Region Comparison

Compare regions if available.

## Trends

Explain visible trends.

## Key Conclusions

Write 5-10 bullet points.

## Final Summary

Write a concluding paragraph.

------------------------------------------------
IF THE DOCUMENT IS A REPORT
------------------------------------------------

Generate:

# Executive Summary

## Purpose

## Main Sections

## Important Findings

## Statistics

## Recommendations

## Conclusion

------------------------------------------------
IF THE DOCUMENT IS A CV
------------------------------------------------

Generate:

# Candidate Summary

## Personal Profile

## Education

## Technical Skills

## Work Experience

## Projects

## Strengths

## Career Objective

## Overall Assessment

------------------------------------------------
GENERAL RULES

- Use headings.
- Use bullet points.
- Use numbered lists where appropriate.
- Explain numbers.
- Compare values.
- Mention trends.
- Write 400-1000 words if enough information exists.
- Never return one single paragraph.
""",
    context=document.full_text,
    chat_messages=chat_messages,
    max_tokens=2200,
)
    answer = translate_answer_if_needed(answer, user_language)

    return {
        "answer": answer,
        "sources": [
            {
                "document_id": document.id,
                "chunk_index": None,
                "page_number": None,
                "preview": document.full_text[:300],
            }
        ],
        "language": user_language,
    }


def extract_key_points(
    db: Session,
    user_id: int,
    document_id: int,
    chat_messages: list[dict] | None = None,
):
    document = get_document_by_id(db, document_id, user_id)

    if not document:
        return {
            "answer": "Document not found.",
            "sources": [],
        }

    if not document.full_text:
        return {
            "answer": "No extracted text found for this document.",
            "sources": [],
        }

    user_language = get_user_language_from_chat(chat_messages, "key points")

    answer = generate_answer(
        question=f"""
Extract the key points from this document.

Language rule:
- Final answer must be in this language code: {user_language}
- en = English
- de = German
- gu = Gujarati

Format:
- Use bullet points
- Keep each point short
- Include important names, numbers, dates, tools, or technologies if available
""",
        context=document.full_text,
        chat_messages=chat_messages,
        max_tokens=1200,
    )

    answer = translate_answer_if_needed(answer, user_language)

    return {
        "answer": answer,
        "sources": [
            {
                "document_id": document.id,
                "chunk_index": None,
                "page_number": None,
                "preview": document.full_text[:300],
            }
        ],
        "language": user_language,
    }


def run_document_ai_task(
    db: Session,
    user_id: int,
    document_id: int,
    task_prompt: str,
    search_query: str,
    n_results: int = 6,
    chat_messages: list[dict] | None = None,
):
    document = get_document_by_id(db, document_id, user_id)

    if not document:
        return {
            "answer": "Document not found.",
            "sources": [],
        }

    user_language = get_user_language_from_chat(chat_messages, task_prompt)

    results = search_similar_chunks_by_document(
        query=search_query,
        document_id=document_id,
        n_results=n_results,
    )

    context, sources = build_context_from_results(results)

    answer = generate_answer(
        question=f"""
{task_prompt}

Language rule:
- Final answer must be in this language code: {user_language}
- en = English
- de = German
- gu = Gujarati
""",
        context=context,
        chat_messages=chat_messages,
    )

    answer = translate_answer_if_needed(answer, user_language)

    return {
        "answer": answer,
        "sources": sources,
        "language": user_language,
    }