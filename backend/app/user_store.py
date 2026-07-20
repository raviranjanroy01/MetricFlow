import asyncio
import uuid
from datetime import UTC, datetime
from typing import TypedDict

import psycopg
from psycopg.rows import dict_row


class User(TypedDict):
    id: str
    name: str
    email: str
    password_hash: str
    created_at: str


class UserStore:
    def __init__(self, database_url: str) -> None:
        self._database_url = database_url

    async def initialize(self) -> None:
        await asyncio.to_thread(self._initialize)

    async def find_by_email(self, email: str) -> User | None:
        return await asyncio.to_thread(self._find_by_email, email)

    async def create(self, name: str, email: str, password_hash: str) -> User | None:
        return await asyncio.to_thread(self._create, name, email, password_hash)

    def _initialize(self) -> None:
        with psycopg.connect(self._database_url) as connection, connection.cursor() as cursor:
            cursor.execute(
                '''
                CREATE TABLE IF NOT EXISTS users (
                    id UUID PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(254) NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL
                )
                '''
            )

    def _find_by_email(self, email: str) -> User | None:
        with psycopg.connect(self._database_url, row_factory=dict_row) as connection, connection.cursor() as cursor:
            cursor.execute(
                'SELECT id::text, name, email, password_hash, created_at::text FROM users WHERE email = %s',
                (email,),
            )
            row = cursor.fetchone()
        return self._to_user(row) if row else None

    def _create(self, name: str, email: str, password_hash: str) -> User | None:
        created_at = datetime.now(UTC)
        with psycopg.connect(self._database_url, row_factory=dict_row) as connection, connection.cursor() as cursor:
            cursor.execute(
                '''
                INSERT INTO users (id, name, email, password_hash, created_at)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (email) DO NOTHING
                RETURNING id::text, name, email, password_hash, created_at::text
                ''',
                (uuid.uuid4(), name, email, password_hash, created_at),
            )
            row = cursor.fetchone()
        return self._to_user(row) if row else None

    @staticmethod
    def _to_user(row: dict[str, object]) -> User:
        return {
            'id': str(row['id']),
            'name': str(row['name']),
            'email': str(row['email']),
            'password_hash': str(row['password_hash']),
            'created_at': str(row['created_at']),
        }
