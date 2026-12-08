
import os
import requests

from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv(
    "API_URL",
    "http://localhost:5000"
).rstrip("/")


def api_request(method, endpoint, **kwargs):

    try:

        response = requests.request(
            method=method,
            url=f"{API_URL}{endpoint}",
            timeout=10,
            **kwargs
        )

        data = response.json()

        if response.ok:

            return {
                "success": True,
                "data": data
            }

        return {
            "success": False,
            "error": data.get("error", "Request failed")
        }

    except requests.exceptions.ConnectionError:

        return {
            "success": False,
            "error": "Backend offline. Run python api.py"
        }

    except (requests.exceptions.RequestException, ValueError) as error:

        return {
            "success": False,
            "error": str(error)
        }


def check_health():
    return api_request("GET", "/health")


def create_short_url(url, alias=None, expiry=None):

    return api_request(
        "POST",
        "/api/shorten",
        json={
            "url": url,
            "custom_alias": alias,
            "expiry_days": expiry
        }
    )


def fetch_urls():
    return api_request("GET", "/api/urls")


def update_url_status(short_code, is_active):

    return api_request(
        "PATCH",
        f"/api/urls/{short_code}",
        json={"is_active": is_active}
    )


def remove_url(short_code):

    return api_request(
        "DELETE",
        f"/api/urls/{short_code}"
    )


def fetch_cache_stats():
    return api_request("GET", "/api/cache/stats")


def clear_cache():
    return api_request("POST", "/api/cache/clear")

def fetch_analytics():

    return api_request(
        "GET",
        "/api/analytics"
    )