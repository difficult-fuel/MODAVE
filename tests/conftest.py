import os
import sys
import tempfile
import pytest

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import create_app
from config import TestingConfig


@pytest.fixture
def client():
    """Provide a Flask test client backed by a fresh temporary SQLite database."""
    fd, db_path = tempfile.mkstemp(prefix="modave_test_", suffix=".db")
    os.close(fd)

    class TempTestConfig(TestingConfig):
        DATABASE_PATH = db_path

    app = create_app(TempTestConfig)
    with app.test_client() as test_client:
        yield test_client

    if os.path.exists(db_path):
        os.remove(db_path)
