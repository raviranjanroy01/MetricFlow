import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from google.auth.exceptions import GoogleAuthError
from google.auth.transport import requests
from google.oauth2 import id_token

load_dotenv(Path(__file__).resolve().parent / ".env")


class GoogleAuthenticationError(ValueError):
    pass


class GoogleAuthenticationUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class GoogleUserInfo:
    subject: str
    email: str
    display_name: str | None
    picture_url: str | None


def get_google_client_id() -> str:
    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    if not client_id:
        raise GoogleAuthenticationUnavailable(
            "Google sign-in is not configured on the server"
        )
    return client_id


def verify_google_credential(credential: str) -> GoogleUserInfo:
    client_id = get_google_client_id()

    try:
        token_data = id_token.verify_oauth2_token(
            credential,
            requests.Request(),
            client_id,
        )
    except (GoogleAuthError, ValueError) as exc:
        raise GoogleAuthenticationError("Invalid Google credential") from exc

    subject = token_data.get("sub")
    email = token_data.get("email")
    if not subject or not email or not token_data.get("email_verified"):
        raise GoogleAuthenticationError("Google account email is not verified")

    return GoogleUserInfo(
        subject=subject,
        email=email.strip().lower(),
        display_name=token_data.get("name"),
        picture_url=token_data.get("picture"),
    )
