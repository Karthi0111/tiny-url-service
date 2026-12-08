
import pytest

from api import create_app


@pytest.fixture
def client():

    app = create_app()

    app.config["TESTING"] = True

    with app.test_client() as client:

        yield client


# Test 14: Health endpoint
def test_health(client):

    response = client.get("/health")

    assert response.status_code == 200

    assert response.get_json()["status"] == "healthy"


# Test 15: Create short URL
def test_create_url(client):

    response = client.post(
        "/api/shorten",
        json={
            "url": "https://www.python.org"
        }
    )

    assert response.status_code == 201

    assert "short_code" in response.get_json()


# Test 16: Invalid URL
def test_invalid_url_api(client):

    response = client.post(
        "/api/shorten",
        json={"url": "invalid-url"}
    )

    assert response.status_code == 400


# Test 17: Redirect
def test_redirect(client):

    response = client.post(
        "/api/shorten",
        json={
            "url": "https://www.python.org",
            "custom_alias": "python"
        }
    )

    assert response.status_code == 201

    response = client.get(
        "/python",
        follow_redirects=False
    )

    assert response.status_code == 302

    assert response.headers["Location"] == (
        "https://www.python.org"
    )


# Test 18: Unknown URL
def test_unknown_url(client):

    response = client.get(
        "/nonexistent"
    )

    assert response.status_code == 404


# Test 19: Disable URL
def test_disable_url(client):

    client.post(
        "/api/shorten",
        json={
            "url": "https://www.python.org",
            "custom_alias": "python"
        }
    )

    response = client.patch(
        "/api/urls/python",
        json={"is_active": False}
    )

    assert response.status_code == 200

    response = client.get("/python")

    assert response.status_code == 410


# Test 20: Analytics
def test_analytics(client):

    client.post(
        "/api/shorten",
        json={
            "url": "https://www.python.org",
            "custom_alias": "python"
        }
    )

    for _ in range(3):

        client.get("/python")

    response = client.get(
        "/api/analytics"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["summary"]["total_links"] == 1

    assert data["summary"]["total_clicks"] == 3


# Test 21: Cache statistics
def test_cache_stats(client):

    client.post(
        "/api/shorten",
        json={
            "url": "https://www.python.org",
            "custom_alias": "python"
        }
    )

    client.get("/python")
    client.get("/python")

    response = client.get(
        "/api/cache/stats"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["hits"] == 1

    assert data["misses"] == 1

    assert data["hit_rate"] == 50.0
