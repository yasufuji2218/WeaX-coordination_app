from __future__ import annotations

import sys
from pathlib import Path

import pytest


BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app import create_app


@pytest.fixture()
def app(tmp_path):
    app = create_app(
        {
            "TESTING": True,
            "DATA_DIR": tmp_path / "data",
            "UPLOAD_DIR": tmp_path / "uploads",
            "GEMINI_API_KEY": "",
            "OPENWEATHER_API_KEY": "",
        }
    )
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()
