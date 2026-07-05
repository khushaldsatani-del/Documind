import pandas as pd

from app.ai.analytics_utils import (
    make_source,
    normalize_column,
    first_numeric_column,
    format_rows,
)
from app.ai.analytics_ai import explain_analytics_result

from app.ai.multilingual_service import translate_answer_if_needed

def build_response(
    plan: dict,
    document,
    raw_result: str,
    sources: list[dict],
    explain: bool = True,
):
    if not explain:
        translated_result = translate_answer_if_needed(
            answer=raw_result,
            target_language=plan.get("language", "en"),
        )

        return {
            "answer": translated_result,
            "sources": sources,
        }

    explained_answer = explain_analytics_result(
        question=plan.get("question", ""),
        raw_result=raw_result,
        document_title=document.title,
    )

    translated_answer = translate_answer_if_needed(
        answer=explained_answer,
        target_language=plan.get("language", "en"),
    )

    return {
        "answer": translated_answer,
        "sources": sources,
    }

def find_year_column(df: pd.DataFrame):
    for col in df.columns:
        if "year" in str(col).lower():
            return col

    return None


def execute_analytics_plan(df: pd.DataFrame, document, plan: dict):
    operation = plan.get("operation")
    target_col = normalize_column(df, plan.get("target_column"))

    if target_col is None:
        target_col = first_numeric_column(df)

    if operation == "count":
        raw_result = f"This document contains {len(df)} records."

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(document, f"Counted rows from {document.title}"),
        )

    if target_col is None:
        return {
            "answer": "I could not find a suitable numeric column for this analytics question.",
            "sources": [],
        }

    if operation == "max":
        row = df.loc[df[target_col].idxmax()]
        raw_result = (
            f"The highest {target_col} is {row[target_col]}.\n\n"
            f"Related row:\n{row.to_string()}"
        )

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(document, f"Calculated maximum from {target_col}"),
        )

    if operation == "min":
        row = df.loc[df[target_col].idxmin()]
        raw_result = (
            f"The lowest {target_col} is {row[target_col]}.\n\n"
            f"Related row:\n{row.to_string()}"
        )

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(document, f"Calculated minimum from {target_col}"),
        )

    if operation == "sum":
        raw_result = f"The total {target_col} is {df[target_col].sum()}."

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(document, f"Calculated sum from {target_col}"),
        )

    if operation == "average":
        raw_result = f"The average {target_col} is {df[target_col].mean():.2f}."

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(document, f"Calculated average from {target_col}"),
        )

    if operation == "median":
        raw_result = f"The median {target_col} is {df[target_col].median():.2f}."

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(document, f"Calculated median from {target_col}"),
        )

    if operation == "std":
        raw_result = (
            f"The standard deviation of {target_col} is "
            f"{df[target_col].std():.2f}."
        )

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(
                document,
                f"Calculated standard deviation from {target_col}",
            ),
        )

    if operation == "filter":
        filter_data = plan.get("filter", {})
        filter_col = normalize_column(df, filter_data.get("column")) or target_col
        operator = filter_data.get("operator")
        value = filter_data.get("value")

        if filter_col is None or operator is None or value is None:
            return {
                "answer": "I could not understand the filter condition.",
                "sources": [],
            }

        if operator == ">":
            filtered = df[df[filter_col] > value]
        elif operator == "<":
            filtered = df[df[filter_col] < value]
        elif operator == ">=":
            filtered = df[df[filter_col] >= value]
        elif operator == "<=":
            filtered = df[df[filter_col] <= value]
        elif operator == "==":
            filtered = df[df[filter_col] == value]
        else:
            return {
                "answer": f"Unsupported filter operator: {operator}",
                "sources": [],
            }

        raw_result = (
            f"Filtered rows where {filter_col} {operator} {value}:\n\n"
            f"{format_rows(filtered)}"
        )

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(
                document,
                f"Filtered {filter_col} {operator} {value}",
            ),
        )

    if operation == "groupby":
        group_col = normalize_column(df, plan.get("group_by"))

        if group_col is None:
            return {
                "answer": "I could not find the group-by column.",
                "sources": [],
            }

        grouped = (
            df.groupby(group_col)[target_col]
            .sum()
            .reset_index()
            .sort_values(by=target_col, ascending=False)
        )

        raw_result = (
            f"{target_col} grouped by {group_col}:\n\n"
            f"{format_rows(grouped, 20)}"
        )

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(document, f"Grouped {target_col} by {group_col}"),
        )

    if operation == "compare":
        compare_data = plan.get("compare", {})
        compare_col = normalize_column(df, compare_data.get("column"))
        values = compare_data.get("values", [])

        if compare_col is None or len(values) < 2:
            return {
                "answer": "I need a comparison column and at least two values.",
                "sources": [],
            }

        rows = df[df[compare_col].astype(str).isin([str(v) for v in values])]
        raw_result = f"Comparison results:\n\n{format_rows(rows, 20)}"

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(document, f"Compared values in {compare_col}"),
        )

    if operation == "trend":
        year_col = find_year_column(df)

        if year_col is None:
            return {
                "answer": "I need a year column to calculate trend.",
                "sources": [],
            }

        trend_df = df.sort_values(by=year_col)
        values = trend_df[target_col].tolist()

        if all(values[i] <= values[i + 1] for i in range(len(values) - 1)):
            trend = "increasing"
        elif all(values[i] >= values[i + 1] for i in range(len(values) - 1)):
            trend = "decreasing"
        else:
            trend = "mixed"

        raw_result = (
            f"The trend for {target_col} is {trend} over time.\n\n"
            f"{format_rows(trend_df, 20)}"
        )

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(
                document,
                f"Trend calculated from {year_col} and {target_col}",
            ),
        )

    if operation == "correlation":
        numeric_df = df.select_dtypes(include="number")

        if numeric_df.shape[1] < 2:
            return {
                "answer": "At least two numeric columns are required for correlation.",
                "sources": [],
            }

        corr = numeric_df.corr()
        raw_result = f"Correlation matrix:\n\n{corr.to_markdown()}"

        return build_response(
            plan=plan,
            document=document,
            raw_result=raw_result,
            sources=make_source(document, "Calculated correlation matrix"),
        )

    if operation == "chart":
        from app.ai.analytics_chart_service import generate_chart

        return generate_chart(
            db=plan.get("db"),
            user_id=plan.get("user_id"),
            df=df,
            document=document,
            plan=plan,
        )
        
    return {
        "answer": "I understood this as an analytics question, but this operation is not supported yet.",
        "sources": [],
    }