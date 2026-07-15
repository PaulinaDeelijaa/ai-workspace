import os
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event, String, Enum as SAEnum, pool, TypeDecorator
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from app.db.session import Base, get_db
import app.models  # noqa: F401
from app.models import User
from app.auth.security import hash_password


class GUID(TypeDecorator):
    impl = String(36)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        return str(value)

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return uuid.UUID(value) if not isinstance(value, uuid.UUID) else value


TEST_DB_URL = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")
USE_SQLITE = TEST_DB_URL.startswith("sqlite")

if USE_SQLITE:
    for table in Base.metadata.tables.values():
        for column in table.columns:
            if isinstance(column.type, PG_UUID):
                column.type = GUID()
            elif isinstance(column.type, SAEnum):
                column.type = String(50)

engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False} if USE_SQLITE else {},
    poolclass=pool.StaticPool if USE_SQLITE else pool.QueuePool,
)

if USE_SQLITE:
    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_conn, connection_record):
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

from app.main import app  # noqa: E402


@pytest.fixture
def db():
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db):
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def test_user(db):
    user = User(
        email="test@example.com",
        hashed_password=hash_password("password123"),
        full_name="Test User",
        is_verified=True,
    )
    db.add(user)
    db.commit()
    return user


@pytest.fixture
def auth_headers(client, test_user):
    response = client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "password123",
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
