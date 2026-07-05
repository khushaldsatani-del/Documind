from sqlalchemy.orm import Session

from app.ai.analytics_chart_executor import execute_chart_plan
from app.services.chart_service import create_generated_chart_record


def generate_chart(
    db: Session,
    user_id: int,
    document,
    df,
    plan: dict,
):
    result = execute_chart_plan(
        df=df,
        document=document,
        plan=plan,
    )

    chart_path = result.get("chart_path")
    chart_url = result.get("chart_url")

    if chart_path and chart_url:
        chart = create_generated_chart_record(
            db=db,
            user_id=user_id,
            document_id=document.id,
            question=plan.get("question", ""),
            chart_type=plan.get("chart_type"),
            chart_path=chart_path,
            chart_url=chart_url,
        )

        result["chart_id"] = chart.id

    return result