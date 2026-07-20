import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.config import Settings
from app.security import create_access_token, hash_password, verify_password
from app.user_store import User, UserStore


class RegisterRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator('password')
    @classmethod
    def password_must_fit_bcrypt(cls, password: str) -> str:
        if len(password.encode('utf-8')) > 72:
            raise ValueError('Password must be at most 72 UTF-8 bytes.')
        return password


class LoginRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    email: EmailStr
    password: str = Field(min_length=1, max_length=72)


class UserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    created_at: str


class AuthResponse(BaseModel):
    user: UserResponse
    token: str


def _public_user(user: User) -> UserResponse:
    return UserResponse(id=user['id'], name=user['name'], email=user['email'], created_at=user['created_at'])


def create_app(settings: Settings | None = None, store: UserStore | None = None) -> FastAPI:
    settings = settings or Settings.from_environment()
    store = store or UserStore(settings.database_url)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        await store.initialize()
        yield

    app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.allowed_origin],
        allow_credentials=False,
        allow_methods=['POST'],
        allow_headers=['Content-Type'],
    )

    @app.post('/api/auth/register', response_model=AuthResponse, status_code=status.HTTP_201_CREATED)
    async def register(payload: RegisterRequest) -> AuthResponse:
        normalized_email = str(payload.email).lower()
        password_hash = await asyncio.to_thread(hash_password, payload.password)
        user = await store.create(payload.name, normalized_email, password_hash)
        if user is None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='An account with this email already exists.')
        return AuthResponse(user=_public_user(user), token=create_access_token(user, settings))

    @app.post('/api/auth/login', response_model=AuthResponse)
    async def login(payload: LoginRequest) -> AuthResponse:
        user = await store.find_by_email(str(payload.email).lower())
        valid_password = user is not None and await asyncio.to_thread(verify_password, payload.password, user['password_hash'])
        if not valid_password:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid email or password.')
        return AuthResponse(user=_public_user(user), token=create_access_token(user, settings))

    return app


app = create_app()
