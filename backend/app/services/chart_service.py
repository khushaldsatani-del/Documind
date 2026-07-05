# from sqlalchemy.orm import Session

import os
from sqlalchemy.orm import Session
from app.models.generated_chart import GeneratedChart

# from app.models.generated_chart import GeneratedChart

def create_generated_chart_record(
    db: Session,
    user_id: int,
    document_id: int,
    question: str,
    chart_type: str | None,
    chart_path: str,
    chart_url: str,
):
    chart = GeneratedChart(
        user_id=user_id,
        document_id=document_id,
        question=question,
        chart_type=chart_type,
        chart_path=chart_path,
        chart_url=chart_url,
    )

    db.add(chart)
    db.commit()
    db.refresh(chart)

    return chart


def get_generated_chart(
    db: Session,
    chart_id: int,
    user_id: int,
):
    return (
        db.query(GeneratedChart)
        .filter(
            GeneratedChart.id == chart_id,
            GeneratedChart.user_id == user_id,
        )
        .first()
    )


def get_user_generated_charts(
    db: Session,
    user_id: int,
):
    return (
        db.query(GeneratedChart)
        .filter(GeneratedChart.user_id == user_id)
        .order_by(GeneratedChart.created_at.desc())
        .all()
    )


def delete_generated_chart(
    db: Session,
    chart: GeneratedChart,
):
    db.delete(chart)
    db.commit()

def get_user_generated_charts(
    db,
    user_id: int,
    document_id: int | None = None,
):
    query = db.query(GeneratedChart).filter(
        GeneratedChart.user_id == user_id
    )

    if document_id:
        query = query.filter(
            GeneratedChart.document_id == document_id
        )

    return query.order_by(
        GeneratedChart.created_at.desc()
    ).all()


def cleanup_user_generated_charts(
    db: Session,
    user_id: int,
):
    charts = (
        db.query(GeneratedChart)
        .filter(GeneratedChart.user_id == user_id)
        .all()
    )

    deleted_files = 0
    deleted_records = 0

    for chart in charts:
        if chart.chart_path and os.path.exists(chart.chart_path):
            os.remove(chart.chart_path)
            deleted_files += 1

        db.delete(chart)
        deleted_records += 1

    db.commit()

    return {
        "deleted_files": deleted_files,
        "deleted_records": deleted_records,
    }