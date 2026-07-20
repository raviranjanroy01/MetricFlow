import os
from datetime import UTC, datetime
from uuid import uuid4

from fastapi.testclient import TestClient

os.environ.setdefault('DATABASE_URL', 'postgresql://unused')

from app.config import Settings
from app.main import create_app


class FakeUserStore:
    def __init__(self) -> None:
        self.users: dict[str, dict[str, str]] = {}

    async def initialize(self) -> None:
        pass

    async def create(self, name: str, email: str, password_hash: str) -> dict[str, str] | None:
        if email in self.users:
            return None
        user = {
            'id': str(uuid4()),
            'name': name,
            'email': email,
            'password_hash': password_hash,
            'created_at': datetime.now(UTC).isoformat(),
        }
        self.users[email] = user
        return user

    async def find_by_email(self, email: str) -> dict[str, str] | None:
        return self.users.get(email)


def client_for() -> TestClient:
    settings = Settings(
        port=4000,
        jwt_secret='test-secret',
        token_expires_in_seconds=3600,
        database_url='postgresql://unused',
        allowed_origin='*',
    )
    return TestClient(create_app(settings, FakeUserStore()))


def test_register_and_login() -> None:
    with client_for() as client:
        registration = client.post('/api/auth/register', json={
            'name': 'Asha Sharma', 'email': 'ASHA@example.com', 'password': 'secure-password-123',
        })
        assert registration.status_code == 201
        registered_user = registration.json()['user']
        assert registered_user['email'] == 'asha@example.com'
        assert registration.json()['token'].count('.') == 2

        login = client.post('/api/auth/login', json={
            'email': 'asha@example.com', 'password': 'secure-password-123',
        })
        assert login.status_code == 200
        assert login.json()['user']['id'] == registered_user['id']


def test_rejects_duplicate_registration_and_invalid_login() -> None:
    with client_for() as client:
        payload = {'name': 'Ravi Kumar', 'email': 'ravi@example.com', 'password': 'secure-password-123'}
        assert client.post('/api/auth/register', json=payload).status_code == 201
        assert client.post('/api/auth/register', json=payload).status_code == 409
        assert client.post('/api/auth/login', json={'email': payload['email'], 'password': 'wrong-password'}).status_code == 401
