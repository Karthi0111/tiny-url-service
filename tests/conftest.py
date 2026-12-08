
import pytest

from src import database
from src.cache import url_cache


@pytest.fixture(autouse=True)
def test_database(tmp_path, monkeypatch):

    # Use a separate temporary database
    test_db = tmp_path / "test_tinylink.db"

    monkeypatch.setattr(
        database,
        "DB_PATH",
        test_db
    )

    url_cache.clear()

    database.initialize_database()

    yield

    url_cache.clear()
