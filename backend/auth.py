import os
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path

import bcrypt
from jose import JWTError, jwt
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def _load_secret_key() -> str:
    environment_secret = os.getenv("SECRET_KEY", "").strip()
    if environment_secret:
        return environment_secret

    secret_path = Path(__file__).resolve().parent / ".secret_key"
    try:
        saved_secret = secret_path.read_text(encoding="utf-8").strip()
        if saved_secret:
            return saved_secret
    except FileNotFoundError:
        pass

    generated_secret = secrets.token_urlsafe(48)
    try:
        secret_path.write_text(generated_secret, encoding="utf-8")
    except OSError:
        return generated_secret
    return generated_secret


SECRET_KEY = _load_secret_key()

def create_access_token(data: dict):
    token_data = data.copy()
    issued_at = datetime.now(timezone.utc)
    expiry_time = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    token_data.update({"exp": expiry_time, "iat": issued_at, "type": "access"})

    return jwt.encode(
        token_data,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")
    if len(password_bytes) > 72:
        raise ValueError("Password must not exceed 72 UTF-8 bytes")
    return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode("utf-8")

def verify_password(plain: str, hashed: str | None) -> bool:
    if not hashed:
        return False
    try:
        return bcrypt.checkpw(
            plain.encode("utf-8"),
            hashed.encode("utf-8"),
        )
    except (TypeError, ValueError):
        return False

def get_email_from_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            return None
        return payload.get("sub")
    
    except JWTError:
        return None
