import os
import tempfile
from pathlib import Path
import pytest

# Set storage before application imports. Tests never open the user's research DB.
_storage = tempfile.TemporaryDirectory(prefix="gb-test-")
os.environ["GREENBENCH_DATA"] = _storage.name
os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(_storage.name) / "test.sqlite")
from app.database.connection import SessionLocal
from app.database.migrate import migrate


@pytest.fixture
def db():
    migrate()
    with SessionLocal() as session:
        yield session
