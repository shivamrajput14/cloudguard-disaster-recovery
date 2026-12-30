import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from backend.app.core.config import settings
from backend.app.db.database import Base
from backend.app.db.session import get_db
from backend.app.main import app
import backend.app.models


@pytest.fixture
def api_client(tmp_path, monkeypatch):

    source_root = tmp_path / "sample-apps"
    source_root.mkdir()

    monkeypatch.setattr(
        settings,
        "allowed_source_root",
        source_root,
    )

    for name in ["payment", "inventory"]:

        source = source_root / name / "data"
        logs = source_root / name / "logs"

        source.mkdir(parents=True)
        logs.mkdir(parents=True)

        (source / "data.json").write_text(
            '{"status": "ok"}',
            encoding="utf-8",
        )

        (logs / "application.log").write_text(
            "INFO Application started\n",
            encoding="utf-8",
        )

    database_path = tmp_path / "test.db"

    engine = create_engine(
        f"sqlite:///{database_path.as_posix()}",
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, record):
        connection.execute("PRAGMA foreign_keys=ON")

    TestSession = sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )

    Base.metadata.create_all(engine)

    def override_get_db():
        with TestSession() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client, source_root

    finally:
        app.dependency_overrides.pop(get_db, None)
        engine.dispose()
