from pathlib import Path

from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models import User
from schemas import PreprocessingConfig
from services.datasets import analyze_dataset, load_dataset, preview_dataset, profile_dataset, save_processed_dataset
from services.preprocessing.pipeline import run_preprocessing_pipeline
from services.reports import get_report_for_user

router = APIRouter(prefix="/datasets", tags=["datasets"])


def _get_dataset_or_404(dataset_id: int, user: User, db: Session):
    report = get_report_for_user(db, user, dataset_id)
    if not report:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Dataset not found")
    return report


def _current_dataset_path(report) -> str:
    return report.processed_path or report.original_path


@router.get("/{dataset_id}/profile")
def get_profile(dataset_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = _get_dataset_or_404(dataset_id, current_user, db)
    return profile_dataset(load_dataset(_current_dataset_path(report)))


@router.post("/{dataset_id}/preprocess")
def preprocess_dataset(
    dataset_id: int,
    config: PreprocessingConfig,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = _get_dataset_or_404(dataset_id, current_user, db)
    original_dataframe = load_dataset(report.original_path)
    processed_dataframe, audit_log = run_preprocessing_pipeline(original_dataframe, config)
    report.processed_path = save_processed_dataset(processed_dataframe)
    report.preprocessing_config = config.model_dump(mode="json")
    report.preprocessing_audit_log = audit_log
    report.total_records = len(original_dataframe)
    report.valid_records = len(processed_dataframe)
    report.duplicates_removed = sum(
        step.get("rows_removed", 0)
        for step in audit_log["steps"]
        if step["operation"] == "remove_duplicates"
    )
    report.details = {**(report.details or {}), "processed_profile": profile_dataset(processed_dataframe)}
    db.commit()
    return {
        "dataset_id": report.id,
        "audit_log": audit_log,
        "profile": profile_dataset(processed_dataframe),
        "preview": preview_dataset(processed_dataframe),
    }


@router.get("/{dataset_id}/preview")
def get_preview(dataset_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = _get_dataset_or_404(dataset_id, current_user, db)
    return preview_dataset(load_dataset(_current_dataset_path(report)))


@router.get("/{dataset_id}/analysis")
def get_analysis(dataset_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = _get_dataset_or_404(dataset_id, current_user, db)
    return analyze_dataset(load_dataset(_current_dataset_path(report)))


@router.get("/{dataset_id}/download")
def download_dataset(dataset_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = _get_dataset_or_404(dataset_id, current_user, db)
    dataset_path = Path(_current_dataset_path(report))
    return FileResponse(dataset_path, media_type="text/csv", filename=f"cleaned-{report.filename}")
