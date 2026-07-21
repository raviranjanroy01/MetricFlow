from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fastapi import Depends
from sqlalchemy.orm import Session

import csv
import io

from database import engine
from database import get_db
from models import User, Report
from models import Base

from schemas import UserLogin, UserCreate
from fastapi import File, HTTPException, UploadFile
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.responses import JSONResponse

from datetime import datetime, timezone

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_email_from_token
)


app = FastAPI()
security = HTTPBearer()
MAX_FILE_SIZE_BYTES = 25 * 1024 * 1024

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
def root():
    return{"message": "Backend running!"}

def get_user_by_email(email: str, db: Session) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    email = get_email_from_token(credentials.credentials)

    if not email:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.query(User).filter(User.email == email).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User no longer exists"
        )

    return user


def calculate_file_metrics(content: bytes, extension: str):
    try:
        text_content = content.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise HTTPException(
            status_code=400,
            detail="File must use UTF-8 text encoding."
        ) from error

    if extension == "csv":
        try:
            rows = list(csv.reader(io.StringIO(text_content), strict=True))
        except csv.Error as error:
            raise HTTPException(
                status_code=400,
                detail="The CSV file is malformed. Please check its quotes and columns."
            ) from error

        data_rows = rows[1:] if rows else []
        total_records = len(data_rows)
        valid_rows = [
            row for row in data_rows
            if any(cell.strip() for cell in row)
        ]
        valid_records = len(valid_rows)
        normalized_records = [
            tuple(cell.strip() for cell in row)
            for row in valid_rows
        ]
    else:
        lines = text_content.splitlines()
        total_records = len(lines)
        valid_lines = [line for line in lines if line.strip()]
        valid_records = len(valid_lines)
        normalized_records = [line.strip() for line in valid_lines]

    duplicates_removed = len(normalized_records) - len(set(normalized_records))
    quality_score = 0.0
    if total_records > 0:
        quality_score = round(
            (valid_records - duplicates_removed) / total_records * 100,
            2
        )

    return total_records, valid_records, duplicates_removed, quality_score

@app.get("/dashboard-summary")
def dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    reports = (db.query(Report).filter(
        Report.user_id == current_user.id,
        Report.processing_status == "Completed"
    ).all())

    total_records = sum(report.total_records for report in reports)
    duplicates_removed = sum(report.duplicates_removed for report in reports)
    clean_records = sum(report.valid_records - report.duplicates_removed for report in reports)
    quality_percent = 0
    if total_records > 0:
        quality_percent = round((clean_records / total_records) * 100, 2)
    return{
        "total_records": total_records,
        "duplicates_removed": duplicates_removed,
        "quality_percent": quality_percent,
        "processing_time": "-"
    }

@app.get("/dashboard-runs")
def dashboard_runs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    reports = (
        db.query(Report)
        .filter(
            Report.user_id == current_user.id,
            Report.processing_status == "Completed"
        )
        .order_by(Report.processed_at.desc())
        .limit(7)
        .all()
    )

    return list(reversed([
        {
            "id": report.id,
            "total_records": report.total_records,
            "label": report.processed_at.strftime("%d %b") if report.processed_at else "Pending",
        }
        for report in reports
    ]))

@app.get("/dashboard-status")
def dashboard_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    reports = (db.query(Report).filter(
        Report.user_id == current_user.id,
        Report.processing_status == "Completed"
    ).all())
    success = sum(report.valid_records - report.duplicates_removed for report in reports)
    warning = sum(report.duplicates_removed for report in reports)
    failed = sum(report.total_records - report.valid_records for report in reports)
    unknown = 0
    total = success + warning + failed + unknown

    return {
        "success": success,
        "warning": warning,
        "failed": failed,
        "unknown": unknown,
        "total": total
    }

@app.get("/reports")
def get_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    reports = (db.query(Report).filter(
        Report.user_id == current_user.id
    ).order_by(Report.uploaded_at.desc()).all())
    return [
        {
            "id": report.id,
            "name": report.filename,
            "type": report.file_type,
            "file_size": report.file_size,
            "records": report.total_records,
            "valid_records": report.valid_records,
            "duplicates": report.duplicates_removed,
            "quality": report.quality_score,
            "status": report.processing_status,
            "processed": (
                report.processed_at.strftime("%b %d, %Y")
                if report.processed_at
                else "Processing"
            ),
            "processed_at": (
                report.processed_at.isoformat()
                if report.processed_at
                else None
            ),
            "uploaded": report.uploaded_at.strftime("%b %d, %Y") if report.uploaded_at else "-",
        }
        for report in reports
    ]


@app.delete("/reports/{report_id}")
def delete_report(
    report_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    report = db.query(Report).filter(
        Report.id == report_id,
        Report.user_id == current_user.id
    ).first()

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    db.delete(report)
    db.commit()

    return {"message": "Report deleted successfully", "report_id": report_id}

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    filename = file.filename or ""
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if extension not in  {"csv", "txt", "log"}:
        raise HTTPException( status_code=400, detail="Only CSV, TXT, and LOG files are allowed.")

    if file.size and file.size > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Files must be 25 MB or smaller.")

    content = await file.read()

    if len(content) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Files must be 25 MB or smaller.")

    total_records, valid_records, duplicates_removed, quality_score = (
        calculate_file_metrics(content, extension)
    )

    report = Report(
        user_id=current_user.id,
        filename=filename,
        file_type=extension.upper(),
        file_size=str(len(content)),
        total_records=total_records,
        valid_records=valid_records,
        duplicates_removed=duplicates_removed,
        quality_score=quality_score,
        processing_status="Completed",
        processed_at=datetime.now(timezone.utc)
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
        "processing_status": report.processing_status
    }

@app.post("/register")
def register_user(
    user:UserCreate,
    db:Session = Depends(get_db)
    
): 
    existing_user = db.query(User).filter(User.email == user.email).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="An account with this email already exists."
        )
    
    
    new_user = User(
        email=user.email,
        password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)    


    return{
        "message": "User created",
        "id": new_user.id
    }

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = (db.query(User).filter(User.email == user.email).first())
    if not db_user or not verify_password(user.password, db_user.password):
        return JSONResponse(
            status_code=401,
            content={"message": "Invalid email or password."}
        )
    
    access_token = create_access_token(data={"sub": db_user.email})
    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer"
    }
