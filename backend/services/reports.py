"""Persistence-facing operations for processing reports and dashboards."""

from sqlalchemy.orm import Session

from models import Report, User


def serialize_report(report: Report) -> dict[str, object]:
    return {
        "id": report.id,
        "name": report.filename,
        "type": report.file_type,
        "file_size": report.file_size,
        "records": report.total_records,
        "valid_records": report.valid_records,
        "duplicates": report.duplicates_removed,
        "quality": report.quality_score,
        "details": report.details or {},
        "status": report.processing_status,
        "processed": report.processed_at.strftime("%b %d, %Y") if report.processed_at else "Processing",
        "processed_at": report.processed_at.isoformat() if report.processed_at else None,
        "uploaded": report.uploaded_at.strftime("%b %d, %Y") if report.uploaded_at else "-",
    }


def get_user_reports(db: Session, user: User) -> list[Report]:
    return (
        db.query(Report)
        .filter(Report.user_id == user.id)
        .order_by(Report.uploaded_at.desc())
        .all()
    )


def get_completed_reports(db: Session, user: User) -> list[Report]:
    return (
        db.query(Report)
        .filter(Report.user_id == user.id, Report.processing_status == "Completed")
        .all()
    )


def get_report_for_user(db: Session, user: User, report_id: int) -> Report | None:
    return db.query(Report).filter(Report.id == report_id, Report.user_id == user.id).first()
