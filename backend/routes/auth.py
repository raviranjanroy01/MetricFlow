from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from fastapi import Depends

from auth import create_access_token, hash_password, verify_password
from database import get_db
from dependencies import get_current_user
from models import User
from schemas import PasswordChange, UserCreate, UserLogin, UserProfileUpdate, UserResponse

router = APIRouter(tags=["authentication"])


@router.post("/register")
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    normalized_email = user.email.strip().lower()
    existing_user = db.query(User).filter(User.email == normalized_email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")

    new_user = User(
        email=normalized_email,
        password=hash_password(user.password),
        display_name=user.display_name.strip() if user.display_name else None,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "message": "User created",
        "access_token": create_access_token(data={"sub": new_user.email}),
        "token_type": "bearer",
        "user": UserResponse.model_validate(new_user).model_dump(),
    }


@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()
    if not db_user or not db_user.password or not verify_password(user.password, db_user.password):
        return JSONResponse(status_code=401, content={"message": "Invalid email or password."})

    return {
        "message": "Login successful",
        "access_token": create_access_token(data={"sub": db_user.email}),
        "token_type": "bearer",
        "user": UserResponse.model_validate(db_user).model_dump(),
    }


@router.get("/me", response_model=UserResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
def update_profile(
    profile: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    current_user.display_name = profile.display_name.strip()
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/me/change-password")
def change_password(
    password_change: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(password_change.current_password, current_user.password):
        raise HTTPException(status_code=400, detail="Current password is incorrect.")
    current_user.password = hash_password(password_change.new_password)
    db.commit()
    return {"message": "Password updated successfully."}
