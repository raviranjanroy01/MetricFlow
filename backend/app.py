from fastapi import FastAPI, Response, status
from fastapi.middleware.cors import CORSMiddleware

from fastapi import Depends
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

import csv
import io

from database import DATABASE_BACKEND, check_database_connection, engine, get_db
from config import settings
from models import GoogleIdentity, User, Report
from models import Base

from schemas import GoogleCredential, UserLogin, UserCreate
from fastapi import File, Form, HTTPException, UploadFile
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from datetime import datetime, timezone

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_email_from_token
)
from google_auth import (
    GoogleAuthenticationError,
    GoogleAuthenticationUnavailable,
    get_google_client_id,
    verify_google_credential,
)


def initialize_database() -> None:
    try:
        Base.metadata.create_all(bind=engine)
    except SQLAlchemyError:
        database_label = "PostgreSQL" if DATABASE_BACKEND == "postgresql" else "SQLite"
        raise RuntimeError(
            f"Could not connect to the configured {database_label} database. "
            "Check backend/.env and ensure the database service and database are available."
        ) from None


app = FastAPI()
security = HTTPBearer(auto_error=False)
initialize_database()

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/health")
def health(response: Response) -> dict[str, object]:
    try:
        connected = check_database_connection()
    except SQLAlchemyError:
        connected = False
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {
        "status": "ok" if connected else "degraded",
        "database": {
            "type": DATABASE_BACKEND,
            "connected": connected,
        },
    }

@app.get("/")
def root():
    return{"message": "Backend running!"}

def get_user_by_email(email: str, db: Session) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db)
):
    if not credentials:
        raise HTTPException(status_code=401, detail="Authentication required")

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


def user_payload(user: User, db: Session) -> dict:
    google_identity = db.query(GoogleIdentity).filter(
        GoogleIdentity.user_id == user.id
    ).first()
    return {
        "id": user.id,
        "email": user.email,
        "name": google_identity.display_name if google_identity else None,
        "picture": google_identity.picture_url if google_identity else None,
        "provider": "google" if google_identity else "password",
    }


def authentication_payload(user: User, db: Session, message: str) -> dict:
    access_token = create_access_token(data={"sub": user.email})
    return {
        "message": message,
        "id": user.id,
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_payload(user, db),
    }


@app.get("/me")
def get_authenticated_user(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return user_payload(current_user, db)

@app.get("/dashboard-summary")
def dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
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
    db: Session = Depends(get_db),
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
    db: Session = Depends(get_db),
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
async def upload_file(
    file: UploadFile = File(...),
    email: str | None = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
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
        user_id=current_user.id,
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
    email = str(user.email).strip().lower()
    existing_user = db.query(User).filter(User.email == email).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="An account with this email already exists."
        )
    
    
    try:
        password_hash = hash_password(user.password)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    new_user = User(
        email=email,
        password=password_hash
    )

    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="An account with this email already exists.",
        ) from exc

    return authentication_payload(new_user, db, "User created")

@app.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    email = str(user.email).strip().lower()
    db_user = db.query(User).filter(User.email == email).first()
    if not db_user or not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return authentication_payload(db_user, db, "Login successful")


@app.post("/auth/google")
def google_login(payload: GoogleCredential, db: Session = Depends(get_db)):
    try:
        google_user = verify_google_credential(payload.credential)
    except GoogleAuthenticationUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except GoogleAuthenticationError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc

    identity = db.query(GoogleIdentity).filter(
        GoogleIdentity.google_subject == google_user.subject
    ).first()

    if identity:
        db_user = db.query(User).filter(User.id == identity.user_id).first()
        if not db_user:
            raise HTTPException(status_code=401, detail="Google account is not linked")
        identity.display_name = google_user.display_name
        identity.picture_url = google_user.picture_url
    else:
        db_user = db.query(User).filter(User.email == google_user.email).first()
        if not db_user:
            db_user = User(email=google_user.email, password=None)
            db.add(db_user)
            db.flush()

        existing_identity = db.query(GoogleIdentity).filter(
            GoogleIdentity.user_id == db_user.id
        ).first()
        if existing_identity:
            raise HTTPException(
                status_code=409,
                detail="This email is linked to another Google account",
            )

        identity = GoogleIdentity(
            user_id=db_user.id,
            google_subject=google_user.subject,
            display_name=google_user.display_name,
            picture_url=google_user.picture_url,
        )
        db.add(identity)

    try:
        db.commit()
        db.refresh(db_user)
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Google account could not be linked",
        ) from exc

    return authentication_payload(db_user, db, "Google login successful")


@app.get("/auth/google/config")
def google_login_config():
    try:
        client_id = get_google_client_id()
    except GoogleAuthenticationUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"client_id": client_id}
