
import hashlib

from datetime import datetime, timedelta, timezone

from src.database import database_session
from src.validators import validate_url, validate_alias

from src.cache import url_cache


CODE_LENGTH = 7
MAX_ATTEMPTS = 100


def utc_now():

    return datetime.now(timezone.utc)


def format_datetime(value):

    return value.strftime("%Y-%m-%d %H:%M:%S")


# Generate SHA-256 based short code
def generate_short_code(url, attempt=0):

    value = f"{url}:{attempt}"

    hash_value = hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()

    return hash_value[:CODE_LENGTH]


# Create shortened URL
def shorten_url(
    original_url,
    custom_alias=None,
    expiry_days=None
):

    if not validate_url(original_url):

        raise ValueError("Invalid URL")

    original_url = original_url.strip()

    if custom_alias is not None:

        if not validate_alias(custom_alias):

            raise ValueError("Invalid custom alias")

    expires_at = None

    if expiry_days is not None:

        if (
            type(expiry_days) is not int
            or not 1 <= expiry_days <= 3650
        ):

            raise ValueError(
                "Expiry must be between 1 and 3650 days"
            )

        expires_at = format_datetime(
            utc_now() + timedelta(days=expiry_days)
        )

    now = format_datetime(utc_now())

    with database_session() as conn:

        # Serialize competing URL creation requests
        conn.execute("BEGIN IMMEDIATE")

        # Check duplicate permanent URLs
        if custom_alias is None and expiry_days is None:

            existing = conn.execute("""
                SELECT *
                FROM urls
                WHERE original_url = ?
                AND is_active = 1
                AND expires_at IS NULL
                ORDER BY id
                LIMIT 1
            """, (original_url,)).fetchone()

            if existing:

                return {
                    **dict(existing),
                    "is_duplicate": True
                }

        # Handle custom alias
        if custom_alias is not None:

            existing = conn.execute("""
                SELECT id
                FROM urls
                WHERE short_code = ?
            """, (custom_alias,)).fetchone()

            if existing:

                raise ValueError(
                    "Custom alias already exists"
                )

            short_code = custom_alias

        else:

            # Generate code and resolve collisions
            for attempt in range(MAX_ATTEMPTS):

                short_code = generate_short_code(
                    original_url,
                    attempt
                )

                existing = conn.execute("""
                    SELECT id
                    FROM urls
                    WHERE short_code = ?
                """, (short_code,)).fetchone()

                if existing is None:

                    break

            else:

                raise RuntimeError(
                    "Unable to generate unique short code"
                )

        # Store URL mapping
        cursor = conn.execute("""
            INSERT INTO urls (
                original_url,
                short_code,
                created_at,
                expires_at
            )
            VALUES (?, ?, ?, ?)
        """, (
            original_url,
            short_code,
            now,
            expires_at
        ))

        row = conn.execute("""
            SELECT *
            FROM urls
            WHERE id = ?
        """, (cursor.lastrowid,)).fetchone()

        return {
            **dict(row),
            "is_duplicate": False
        }


# Retrieve URL details
def get_url(short_code):

    with database_session() as conn:

        row = conn.execute("""
            SELECT *
            FROM urls
            WHERE short_code = ?
        """, (short_code,)).fetchone()

        return dict(row) if row else None


# Check whether URL is expired
def is_expired(url):

    expires_at = url.get("expires_at")

    if expires_at is None:

        return False

    expiry = datetime.strptime(
        expires_at,
        "%Y-%m-%d %H:%M:%S"
    ).replace(tzinfo=timezone.utc)

    return utc_now() >= expiry


# Retrieve URL and record a click

def resolve_url(short_code, referrer=None):

    with database_session() as conn:

        conn.execute("BEGIN IMMEDIATE")

        # Check in-memory cache
        cached = url_cache.get(short_code)

        if cached is not None:

            # Verify current database status
            row = conn.execute("""
                SELECT id, is_active, expires_at
                FROM urls
                WHERE short_code = ?
            """, (short_code,)).fetchone()

            if row is None:

                url_cache.invalidate(short_code)

                return {"status": "not_found"}

            url = {
                **cached,
                **dict(row)
            }

        else:

            # Retrieve complete mapping from database
            row = conn.execute("""
                SELECT *
                FROM urls
                WHERE short_code = ?
            """, (short_code,)).fetchone()

            if row is None:

                return {"status": "not_found"}

            url = dict(row)

        # Validate active status
        if not url["is_active"]:

            url_cache.invalidate(short_code)

            return {"status": "inactive"}

        # Validate expiration
        if is_expired(url):

            url_cache.invalidate(short_code)

            return {"status": "expired"}

        # Store valid mapping in cache
        if cached is None:

            url_cache.put(short_code, {
                "original_url": url["original_url"]
            })

        # Update total clicks
        conn.execute("""
            UPDATE urls
            SET click_count = click_count + 1
            WHERE id = ?
        """, (url["id"],))

        # Store click event
        conn.execute("""
            INSERT INTO click_events (
                url_id,
                clicked_at,
                referrer
            )
            VALUES (?, ?, ?)
        """, (
            url["id"],
            format_datetime(utc_now()),
            referrer
        ))

        return {
            "status": "success",
            "original_url": url["original_url"],
            "cache_hit": cached is not None
        }



# Retrieve all shortened URLs
def get_all_urls():

    with database_session() as conn:

        rows = conn.execute("""
            SELECT *
            FROM urls
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# Disable or enable a URL

def set_url_status(short_code, is_active):

    with database_session() as conn:

        cursor = conn.execute("""
            UPDATE urls
            SET is_active = ?
            WHERE short_code = ?
        """, (
            int(bool(is_active)),
            short_code
        ))

        updated = cursor.rowcount > 0

        if updated:

            url_cache.invalidate(short_code)

    return updated



# Permanently delete URL

def delete_url(short_code):

    with database_session() as conn:

        cursor = conn.execute("""
            DELETE FROM urls
            WHERE short_code = ?
        """, (short_code,))

        deleted = cursor.rowcount > 0

        if deleted:

            url_cache.invalidate(short_code)

    return deleted

