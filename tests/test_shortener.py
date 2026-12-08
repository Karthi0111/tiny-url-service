
import pytest

from datetime import timedelta

from src import shortener
from src.database import database_session
from src.cache import LRUCache, url_cache

from src.shortener import (
    shorten_url,
    get_url,
    resolve_url,
    set_url_status,
    delete_url,
    utc_now,
    format_datetime
)


# Test 1: Valid URL
def test_valid_url():

    result = shorten_url(
        "https://www.python.org"
    )

    assert len(result["short_code"]) == 7

    assert result["original_url"] == (
        "https://www.python.org"
    )


# Test 2: Invalid URL
def test_invalid_url():

    with pytest.raises(ValueError):

        shorten_url("invalid-url")


# Test 3: Duplicate URL
def test_duplicate_url():

    first = shorten_url(
        "https://www.python.org"
    )

    second = shorten_url(
        "https://www.python.org"
    )

    assert first["short_code"] == second["short_code"]

    assert second["is_duplicate"] is True


# Test 4: Custom alias
def test_custom_alias():

    result = shorten_url(
        "https://www.github.com",
        custom_alias="mygithub"
    )

    assert result["short_code"] == "mygithub"


# Test 5: Duplicate alias
def test_duplicate_alias():

    shorten_url(
        "https://www.github.com",
        custom_alias="mygithub"
    )

    with pytest.raises(ValueError):

        shorten_url(
            "https://www.google.com",
            custom_alias="mygithub"
        )


# Test 6: Hash collision
def test_hash_collision(monkeypatch):

    shorten_url(
        "https://example.com",
        custom_alias="abcdefg"
    )

    def fake_generate_code(url, attempt=0):

        if attempt == 0:
            return "abcdefg"

        return "xyz1234"

    monkeypatch.setattr(
        shortener,
        "generate_short_code",
        fake_generate_code
    )

    result = shorten_url(
        "https://www.python.org"
    )

    assert result["short_code"] == "xyz1234"


# Test 7: URL expiration
def test_expired_url():

    result = shorten_url(
        "https://www.python.org",
        expiry_days=1
    )

    code = result["short_code"]

    past_time = format_datetime(
        utc_now() - timedelta(days=1)
    )

    with database_session() as conn:

        conn.execute("""
            UPDATE urls
            SET expires_at = ?
            WHERE short_code = ?
        """, (past_time, code))

    response = resolve_url(code)

    assert response["status"] == "expired"


# Test 8: Disabled URL
def test_disabled_url():

    result = shorten_url(
        "https://www.python.org"
    )

    code = result["short_code"]

    set_url_status(code, False)

    response = resolve_url(code)

    assert response["status"] == "inactive"


# Test 9: Click tracking
def test_click_tracking():

    result = shorten_url(
        "https://www.python.org"
    )

    code = result["short_code"]

    for _ in range(5):

        response = resolve_url(code)

        assert response["status"] == "success"

    updated = get_url(code)

    assert updated["click_count"] == 5

    with database_session() as conn:

        count = conn.execute("""
            SELECT COUNT(*)
            FROM click_events
            WHERE url_id = ?
        """, (result["id"],)).fetchone()[0]

    assert count == 5


# Test 10: Cache retrieval
def test_cache_hit():

    result = shorten_url(
        "https://www.python.org"
    )

    code = result["short_code"]

    first = resolve_url(code)

    second = resolve_url(code)

    assert first["cache_hit"] is False

    assert second["cache_hit"] is True


# Test 11: LRU eviction
def test_cache_eviction():

    cache = LRUCache(capacity=2)

    cache.put("A", {"url": "url_a"})
    cache.put("B", {"url": "url_b"})

    # Access A, making B least recently used
    cache.get("A")

    # Adding C should evict B
    cache.put("C", {"url": "url_c"})

    assert cache.get("B") is None

    assert cache.get("A") is not None

    assert cache.get("C") is not None

    assert cache.stats()["evictions"] == 1


# Test 12: Cache invalidation
def test_cache_invalidation():

    result = shorten_url(
        "https://www.python.org"
    )

    code = result["short_code"]

    resolve_url(code)

    assert url_cache.stats()["size"] == 1

    set_url_status(code, False)

    assert url_cache.stats()["size"] == 0

    assert resolve_url(code)["status"] == "inactive"


# Test 13: URL deletion
def test_delete_url():

    result = shorten_url(
        "https://www.python.org"
    )

    code = result["short_code"]

    resolve_url(code)

    assert delete_url(code) is True

    assert get_url(code) is None

    assert url_cache.stats()["size"] == 0

    assert resolve_url(code)["status"] == "not_found"
