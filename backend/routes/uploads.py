from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models import Report, User
from services.preprocessing.profiler import (
    calculate_file_metrics,
    generate_preprocessing_report,
)
from services.datasets import load_dataset, profile_dataset, store_original_dataset

router = APIRouter(tags=["uploads"])

MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024
ALLOWED_EXTENSIONS = {"csv", "txt", "log"}


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    filename = file.filename or ""
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only CSV, TXT, and LOG files are allowed.")
    if file.size and file.size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Files must be 25 MB or smaller.")

    content = await file.read()
    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Files must be 25 MB or smaller.")

    total_records, valid_records, duplicates_removed, quality_score = calculate_file_metrics(content, extension)
    preprocessing_report = generate_preprocessing_report(content, extension, {
        "total_records": total_records,
        "valid_records": valid_records,
        "duplicates_removed": duplicates_removed,
        "quality_score": quality_score,
    })
    original_path = store_original_dataset(content, extension) if extension == "csv" else None
    csv_profile = profile_dataset(load_dataset(original_path)) if original_path else None
    report = Report(
        user_id=current_user.id,
        filename=filename,
        file_type=extension.upper(),
        file_size=str(len(content)),
        total_records=preprocessing_report["total_records"],
        valid_records=preprocessing_report["valid_records"],
        duplicates_removed=preprocessing_report["duplicates_removed"],
        quality_score=preprocessing_report["quality_score"],
        details=preprocessing_report["details"],
        original_path=original_path,
        processed_path=original_path,
        preprocessing_audit_log=[],
        processing_status="Completed",
        processed_at=datetime.now(timezone.utc),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return {
        "message": "File recieved sucessfully",
        "filename": filename,
        "size_bytes": len(content),
        "user_id": current_user.id,
        "report_id": report.id,
        "total_records": report.total_records,
        "valid_records": report.valid_records,
        "duplicates_removed": report.duplicates_removed,
        "quality_score": report.quality_score,
        "details": report.details or {},
        "profile": csv_profile,
        "processing_status": report.processing_status,
    }
