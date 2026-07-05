import os

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.services.chart_cleanup_service import cleanup_old_charts

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.services.chart_service import get_user_generated_charts
from app.services.chart_service import (
    get_generated_chart,
    delete_generated_chart,
    cleanup_user_generated_charts,
)

router = APIRouter(prefix="/charts", tags=["Charts"])

CHART_DIR = "generated_charts"




@router.get("/history")
def get_chart_history(
    document_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    charts = get_user_generated_charts(
        db=db,
        user_id=current_user.id,
        document_id=document_id,
    )

    return [
        {
            "id": chart.id,
            "document_id": chart.document_id,
            "question": chart.question,
            "chart_type": chart.chart_type,
            "chart_path": chart.chart_path,
            "chart_url": chart.chart_url,
            "created_at": chart.created_at,
        }
        for chart in charts
    ]

@router.delete("/cleanup/all")
def cleanup_charts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = cleanup_user_generated_charts(
        db=db,
        user_id=current_user.id,
    )

    return {
        "message": "Chart cleanup completed successfully.",
        **result,
    }


@router.get("/{filename}")
def get_chart(filename: str):
    safe_filename = os.path.basename(filename)
    file_path = os.path.join(CHART_DIR, safe_filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Chart not found")

    return FileResponse(
        path=file_path,
        media_type="image/png",
        filename=safe_filename,
    )


@router.get("/{filename}/download")
def download_chart(filename: str):
    safe_filename = os.path.basename(filename)
    file_path = os.path.join(CHART_DIR, safe_filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Chart not found")

    return FileResponse(
        path=file_path,
        media_type="image/png",
        filename=safe_filename,
    )

@router.delete("/cleanup")
def cleanup_charts(max_age_hours: int = 24):
    deleted = cleanup_old_charts(max_age_hours=max_age_hours)

    return {
        "message": "Chart cleanup completed.",
        "deleted_charts": deleted,
    }


@router.delete("/{chart_id}")
def delete_chart(
    chart_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    chart = get_generated_chart(
        db=db,
        chart_id=chart_id,
        user_id=current_user.id,
    )

    if not chart:
        raise HTTPException(status_code=404, detail="Chart not found")

    delete_generated_chart(db=db, chart=chart)

    return {
        "message": "Chart deleted successfully.",
        "chart_id": chart_id,
    }



