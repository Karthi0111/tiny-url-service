
import os

from flask import Flask, request, jsonify, redirect
from dotenv import load_dotenv

from src.database import initialize_database
from src.cache import url_cache

from src.analytics import get_analytics

from src.shortener import (
    shorten_url,
    get_url,
    get_all_urls,
    resolve_url,
    set_url_status,
    delete_url,
    is_expired
)


load_dotenv()

BASE_URL = os.getenv(
    "BASE_URL",
    "http://localhost:5000"
).rstrip("/")


def create_app():

    app = Flask(__name__)

    initialize_database()

    # Serialize URL information
    def serialize_url(url):

        return {
            **url,
            "short_url": (
                f"{BASE_URL}/{url['short_code']}"
            ),
            "is_expired": is_expired(url)
        }


    # Home endpoint
    @app.get("/")
    def home():

        return jsonify({
            "service": "TinyLink API",
            "version": "1.0.0",
            "status": "running"
        })


    # Health check
    @app.get("/health")
    def health():

        return jsonify({
            "status": "healthy"
        }), 200


    # CREATE shortened URL
    @app.post("/api/shorten")
    def create_short_url():

        data = request.get_json(silent=True)

        if not isinstance(data, dict):

            return jsonify({
                "error": "JSON request body required"
            }), 400

        try:

            result = shorten_url(
                original_url=data.get("url"),
                custom_alias=data.get("custom_alias"),
                expiry_days=data.get("expiry_days")
            )

            status_code = (
                200 if result["is_duplicate"]
                else 201
            )

            return jsonify(
                serialize_url(result)
            ), status_code

        except ValueError as error:

            status = (
                409
                if str(error) == "Custom alias already exists"
                else 400
            )

            return jsonify({
                "error": str(error)
            }), status

        except RuntimeError:

            return jsonify({
                "error": "Unable to generate short URL"
            }), 503


    # READ all URLs
    @app.get("/api/urls")
    def list_urls():

        urls = get_all_urls()

        return jsonify({
            "total": len(urls),
            "urls": [
                serialize_url(url)
                for url in urls
            ]
        }), 200


    # READ individual URL
    @app.get("/api/urls/<short_code>")
    def url_details(short_code):

        url = get_url(short_code)

        if url is None:

            return jsonify({
                "error": "URL not found"
            }), 404

        return jsonify(
            serialize_url(url)
        ), 200


    # UPDATE URL status
    @app.patch("/api/urls/<short_code>")
    def update_url(short_code):

        data = request.get_json(silent=True)

        if (
            not isinstance(data, dict)
            or type(data.get("is_active")) is not bool
        ):

            return jsonify({
                "error": "is_active must be true or false"
            }), 400

        updated = set_url_status(
            short_code,
            data["is_active"]
        )

        if not updated:

            return jsonify({
                "error": "URL not found"
            }), 404

        return jsonify({
            "message": "URL status updated",
            "short_code": short_code,
            "is_active": data["is_active"]
        }), 200


    # DELETE shortened URL
    @app.delete("/api/urls/<short_code>")
    def remove_url(short_code):

        deleted = delete_url(short_code)

        if not deleted:

            return jsonify({
                "error": "URL not found"
            }), 404

        return jsonify({
            "message": "URL deleted successfully"
        }), 200


    # Redirect to original URL
    @app.get("/<short_code>")
    def redirect_url(short_code):

        result = resolve_url(
            short_code,
            referrer=request.referrer
        )

        status = result["status"]

        if status == "not_found":

            return jsonify({
                "error": "Short URL not found"
            }), 404

        if status == "inactive":

            return jsonify({
                "error": "Short URL is disabled"
            }), 410

        if status == "expired":

            return jsonify({
                "error": "Short URL has expired"
            }), 410

        response = redirect(
            result["original_url"],
            code=302
        )

        response.headers["Cache-Control"] = "no-store"

        # NEW: Cache hit or miss header
        response.headers["X-Cache"] = (
            "HIT" if result.get("cache_hit") else "MISS"
        )

        return response


    # NEW: Cache statistics
    @app.get("/api/cache/stats")
    def cache_stats():

        return jsonify(
            url_cache.stats()
        ), 200


    # NEW: Clear cache
    @app.post("/api/cache/clear")
    def clear_cache():

        url_cache.clear()

        return jsonify({
            "message": "Cache cleared successfully"
        }), 200

        # Analytics endpoint
    @app.get("/api/analytics")
    def analytics():

        return jsonify(
            get_analytics()
        ), 200


    return app


app = create_app()


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
