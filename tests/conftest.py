import os
from pathlib import Path

TEST_DIR = Path(__file__).parent
TEST_DB = TEST_DIR / ".test-pramrekha.db"
TEST_SOURCE_DIR = TEST_DIR / ".test-source-files"
TEST_SOURCE_DIR.mkdir(exist_ok=True)
os.environ["PRAMREKHA_DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["PRAMREKHA_SOURCE_DIR"] = str(TEST_SOURCE_DIR)

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from backend.infrastructure.persistence.database import Base, engine
from backend.modules.projects.api import SOURCE_DIR


@pytest.fixture(scope="session")
def client():
    existing_source_files = set(SOURCE_DIR.glob("*")) if SOURCE_DIR.exists() else set()
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    TEST_DB.unlink(missing_ok=True)
    if SOURCE_DIR.exists():
        for path in set(SOURCE_DIR.glob("*")) - existing_source_files:
            path.unlink(missing_ok=True)
