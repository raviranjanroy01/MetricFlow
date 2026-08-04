from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe
from urllib.parse import urlencode

import httpx
from fastapi import APIRouter, HTTPException
from fastapi.responses import RedirectResponse
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from fastapi import Depends

from auth import ALGORITHM, SECRET_KEY, create_access_token
from config import settings
from database import get_db
from models import User

router = APIRouter(prefix="/auth/google", tags=["google authentication"])
GOOGLE_AUTHORIZE_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://openidconnect.googleapis.com/v1/userinfo"


def _require_google_configuration() -> None:
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(status_code=503, detail="Google sign-in is not configured on this installation.")


@router.get("/login")
def start_google_login():
    _require_google_configuration()
    state = jwt.encode(
        {"nonce": token_urlsafe(24), "exp": datetime.now(timezone.utc) + timedelta(minutes=10)},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    query = urlencode({
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "prompt": "select_account",
    })
    return RedirectResponse(f"{GOOGLE_AUTHORIZE_URL}?{query}")


@router.get("/callback")
async def complete_google_login(code: str, state: str, db: Session = Depends(get_db)):
    _require_google_configuration()
    try:
        jwt.decode(state, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError as error:
        raise HTTPException(status_code=400, detail="Google sign-in state has expired. Please try again.") from error

    async with httpx.AsyncClient(timeout=10) as client:
        token_response = await client.post(GOOGLE_TOKEN_URL, data={
            "code": code,
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uri": settings.google_redirect_uri,
            "grant_type": "authorization_code",
        })
        if token_response.is_error:
            raise HTTPException(status_code=400, detail="Google could not authorize this sign-in.")
        access_token = token_response.json().get("access_token")
        userinfo_response = await client.get(
            GOOGLE_USERINFO_URL,
            headers={"Authorization": f"Bearer {access_token}"},
        )
    if userinfo_response.is_error:
        raise HTTPException(status_code=400, detail="Google account details could not be retrieved.")

    profile = userinfo_response.json()
    if not profile.get("email") or not profile.get("email_verified"):
        raise HTTPException(status_code=400, detail="Google did not provide a verified email address.")
    email = profile["email"].strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(email=email, password=None, display_name=profile.get("name"))
        db.add(user)
        db.commit()

    frontend_url = "http://localhost:5173"
    token = create_access_token(data={"sub": email})
    return RedirectResponse(f"{frontend_url}/login?google_token={token}")
