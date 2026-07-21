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
from fastapi import File, Form, HTTPException, UploadFile
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from datetime import datetime, timezone

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_email_from_token
)


app = FastAPI()
security = HTTPBearer()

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

@app.get("/dashboard-summary")
def dashboard_summary(email: str, db:Session = Depends(get_db)):
    user = get_user_by_email(email, db)
    reports = (db.query(Report).filter(
        Report.user_id == user.id,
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
def dashboard_runs(email: str, db: Session = Depends(get_db)):
    user = get_user_by_email(email, db)
    reports = (
        db.query(Report)
        .filter(
            Report.user_id == user.id,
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
def dashboard_status(email: str, db: Session = Depends(get_db)):
    user = get_user_by_email(email, db)
    reports = (db.query(Report).filter(
        Report.user_id == user.id,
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
            "name": report.filename,
            "type": report.file_type,
            "records": report.total_records,
            "duplicates": report.duplicates_removed,
            "quality": report.quality_score,
            "status": report.processing_status,
            "processed": (
                report.processed_at.strftime("%b %d, %Y")
                if report.processed_at
                else "Processing"
            ),
        }
        for report in reports
    ]

@app.post("/upload")
async def upload_file(file: UploadFile = File(...), email: str =Form(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""

    if extension not in  {"csv", "txt", "log"}:
        raise HTTPException( status_code=400, detail="Only CSV, TXT, and LOG files are allowed.")
    
    content = await file.read()

    total_records = 0
    valid_records = 0
    duplicates_removed = 0
    quality_score = 0.0

    if extension == "csv":
        text_content = content.decode("utf-8-sig")
        rows = list(csv.reader(io.StringIO(text_content)))

        data_rows = rows[1:]
        total_records = len(data_rows)

        valid_records = sum(
            any(cell.strip() for cell in row)
            for row in data_rows
        )
        valid_rows = [ row for row in data_rows if any(cell.strip() for cell in row) ]
        normalized_row = [ tuple(cell.strip() for cell in row) for row in valid_rows ]

        duplicates_removed = len(normalized_row) - len(set(normalized_row))

        if total_records > 0:
            quality_score = round((valid_records - duplicates_removed) / total_records * 100, 2)

    report = Report(
        user_id=user.id,
        filename=file.filename,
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
        "filename": file.filename,
        "size_bytes": len(content),
        "user_id": user.id,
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
        password=hash_pasword(user.password)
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
    if not db_user:
        return {"message": "User not found"}
    
    if not verify_password(user.password, db_user.password):
        return {"message": "wrong password"}
    
    access_token = create_access_token(data={"sub": db_user.email})
    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer"
    }
