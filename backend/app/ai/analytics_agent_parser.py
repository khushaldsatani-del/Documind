import json
import logging

from groq import Groq

from app.core.config import settings


logger = logging.getLogger(__name__)
client = Groq(api_key=settings.GROQ_API_KEY)


DEFAULT_PLAN = {
    "operation": "unknown",
    "target_column": None,
    "group_by": None,
    "filter": {
        "column": None,
        "operator": None,
        "value": None,
    },
    "compare": {
        "column": None,
        "values": [],
    },
    "limit": None,
    "chart_type": None,
    "x_axis": None,
    "y_axis": None,
}


def parse_analytics_question_with_ai(question: str, columns: list[str]) -> dict:
    prompt = f"""
You are an analytics query parser.

Convert the user question into valid JSON only.

Available columns:
{columns}

Supported operations:
count, max, min, sum, average, median, std, filter, compare, groupby, trend, correlation, chart

Supported chart types:
line, bar, pie, scatter, histogram

Return exactly this JSON structure:
{{
  "operation": "chart",
  "target_column": "Accidents",
  "group_by": null,
  "filter": {{
    "column": null,
    "operator": null,
    "value": null
  }},
  "compare": {{
    "column": null,
    "values": []
  }},
  "limit": null,
  "chart_type": "line",
  "x_axis": "Year",
  "y_axis": "Accidents"
}}

Rules:
- Return JSON only.
- Use only available column names.
- Do not invent column names.
- For chart questions:
  - Use "line" for trends over time.
  - Use "bar" for category comparison.
  - Use "pie" for share or percentage composition.
  - Use "scatter" for relationship or correlation between two numeric columns.
  - Use "histogram" for distribution questions.
- For "above", "greater than", "more than", use ">".
- For "below", "less than", "under", use "<".
- If unsure, choose the most relevant numeric column as target_column.
- If no chart is requested, chart_type, x_axis, and y_axis can be null.

User question:
{question}
"""

    try:
        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_completion_tokens=500,
        )

        content = response.choices[0].message.content.strip()
        plan = json.loads(content)

        return {**DEFAULT_PLAN, **plan}

    except Exception as error:
        logger.exception("Analytics parser error: %s", error)
        return DEFAULT_PLAN.copy()