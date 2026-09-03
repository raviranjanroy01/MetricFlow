from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models import User
from schemas import ReportResponse
from services.reports import get_completed_reports, get_user_reports, serialize_report

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard-summary")
def dashboard_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reports = get_completed_reports(db, current_user)
    total_records = sum(report.total_records for report in reports)
    duplicates_removed = sum(report.duplicates_removed for report in reports)
    clean_records = sum(report.valid_records - report.duplicates_removed for report in reports)
    return {
        "total_records": total_records,
        "duplicates_removed": duplicates_removed,
        "quality_percent": round(clean_records / total_records * 100, 2) if total_records else 0,
        "processing_time": "-",
    }


@router.get("/dashboard-runs")
def dashboard_runs(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reports = get_completed_reports(db, current_user)
    reports = sorted(reports, key=lambda report: report.processed_at or report.uploaded_at, reverse=True)[:7]
    return list(reversed([{"id": report.id, "total_records": report.total_records, "label": report.processed_at.strftime("%d %b") if report.processed_at else "Pending"} for report in reports]))


@router.get("/dashboard-status")
def dashboard_status(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reports = get_completed_reports(db, current_user)
    success = sum(report.valid_records - report.duplicates_removed for report in reports)
    warning = sum(report.duplicates_removed for report in reports)
    failed = sum(report.total_records - report.valid_records for report in reports)
    return {"success": success, "warning": warning, "failed": failed, "unknown": 0, "total": success + warning + failed}


@router.get("/reports", response_model=list[ReportResponse])
def get_reports(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [serialize_report(report) for report in get_user_reports(db, current_user)]
