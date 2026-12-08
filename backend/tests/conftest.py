import asyncio
import os
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://postgres@127.0.0.1:55432/rhombicosidodecahedron_test",
)
os.environ.setdefault(
    "ALEMBIC_DATABASE_URL",
    os.environ["DATABASE_URL"],
)
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-not-for-production")

from collections.abc import AsyncGenerator, Iterator  # noqa: E402

import pytest  # noqa: E402
import pytest_asyncio  # noqa: E402
from httpx import ASGITransport, AsyncClient  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession  # noqa: E402

import app.db.models  # noqa: F401,E402
from app.core.config import get_settings  # noqa: E402
from app.db.base import Base  # noqa: E402
from app.db.session import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def database() -> Iterator[None]:
    settings = get_settings()
    sync_url = (settings.alembic_database_url or settings.database_url).replace(
        "+asyncpg", "+psycopg"
    )
    sync_engine = create_engine(sync_url, pool_pre_ping=True)
    try:
        with sync_engine.begin() as connection:
            connection.execute(text("CREATE EXTENSION IF NOT EXISTS citext"))
            Base.metadata.drop_all(connection)
            Base.metadata.create_all(connection)
    except Exception as exc:  # pragma: no cover - depends on local environment
        sync_engine.dispose()
        pytest.skip(f"PostgreSQL is not available: {exc}")

    yield

    try:
        with sync_engine.begin() as connection:
            Base.metadata.drop_all(connection)
    finally:
        sync_engine.dispose()


@pytest_asyncio.fixture
async def db_session(database: None) -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def client(database: None) -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as http_client:
        yield http_client
