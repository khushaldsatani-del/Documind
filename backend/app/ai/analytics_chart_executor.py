from app.ai.analytics_utils import (
    normalize_column,
    first_numeric_column,
    format_rows,
)
from app.ai.analytics_chart_builder import build_chart
from app.ai.analytics_chart_ai import explain_chart_result
from app.ai.multilingual_service import translate_answer_if_needed

def find_default_x_column(df, y_column):
    for column in df.columns:
        if column != y_column:
            return column

    return None


def build_data_preview(df, x_column, y_column):
    if x_column:
        preview_df = df[[x_column, y_column]]
    else:
        preview_df = df[[y_column]]

    return format_rows(preview_df, 20)


def execute_chart_plan(df, document, plan: dict):
    chart_type = plan.get("chart_type") or "bar"

    x_column = normalize_column(
        df,
        plan.get("x_axis") or plan.get("x_column"),
    )

    y_column = normalize_column(
        df,
        plan.get("y_axis") or plan.get("y_column") or plan.get("target_column"),
    )

    if y_column is None:
        y_column = first_numeric_column(df)

    if y_column is None:
        return {
            "answer": "I could not find a numeric column for chart generation.",
            "sources": [],
        }

    if x_column is None and chart_type != "histogram":
        x_column = find_default_x_column(df, y_column)

    try:
        chart_path = build_chart(
            df=df,
            chart_type=chart_type,
            x_column=x_column,
            y_column=y_column,
            title=f"{y_column} {chart_type} chart",
        )
    except Exception as error:
        return {
            "answer": f"Chart generation failed: {str(error)}",
            "sources": [],
        }

    data_preview = build_data_preview(
        df=df,
        x_column=x_column,
        y_column=y_column,
    )

    answer = explain_chart_result(
        question=plan.get("question", ""),
        chart_type=chart_type,
        x_column=x_column,
        y_column=y_column,
        data_preview=data_preview,
        document_title=document.title,
    )

    answer = translate_answer_if_needed(
        answer=answer,
        target_language=plan.get("language", "en"),
    )
    chart_url = "/" + chart_path.replace("\\", "/")

    return {
    "answer": answer,
    "chart_path": chart_path,
    "chart_url": chart_url,
    "language": plan.get("language", "en"),
    "sources": [
        {
            "document_id": document.id,
            "document_title": document.title,
            "page_number": None,
            "chunk_index": None,
            "preview": f"Generated {chart_type} chart using {x_column} and {y_column}",
        }
    ],
}