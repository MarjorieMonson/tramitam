import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture()
def db(tmp_path, monkeypatch):
    ruta = str(tmp_path / "test.db")
    monkeypatch.setenv("TRAMITAM_DB", ruta)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    from app.db import init_db
    init_db(ruta)
    return ruta


@pytest.fixture()
def client(db):
    from fastapi.testclient import TestClient

    from app.main import app
    with TestClient(app) as c:
        yield c
