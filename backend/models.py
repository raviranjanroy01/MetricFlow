from sqlalchemy import JSON, Column, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class User(Base):
    __tablename__= "user"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True)
    password = Column(String)
    display_name = Column(String, nullable=True)
    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")


class GoogleIdentity(Base):
    __tablename__ = "google_identities"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("user.id"), nullable=False, unique=True)
    google_subject = Column(String, nullable=False, unique=True, index=True)
    display_name = Column(String, nullable=True)
    picture_url = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("user.id"), nullable=False)
    user = relationship("User", back_populates="reports")

    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    file_size = Column(String, nullable=False)

    total_records = Column(Integer, default=0)
    valid_records = Column(Integer, default=0)
    duplicates_removed = Column(Integer, default=0)
    quality_score = Column(Float, default=0.0)
    details = Column(JSON, nullable=True)
    original_path = Column(String, nullable=True)
    processed_path = Column(String, nullable=True)
    preprocessing_config = Column(JSON, nullable=True)
    preprocessing_audit_log = Column(JSON, nullable=True)

    processing_status = Column(String, default="Uploaded")
    error_message = Column(String, nullable=True)

    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True), nullable=True)
