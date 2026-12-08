
import re
from urllib.parse import urlparse


RESERVED_ALIASES = {
    "api",
    "admin",
    "health",
    "static",
    "favicon.ico"
}


def validate_url(url):

    if not isinstance(url, str):
        return False

    url = url.strip()

    if not url or len(url) > 4096:
        return False

    if any(char.isspace() for char in url):
        return False

    if "\\" in url:
        return False

    try:

        parsed = urlparse(url)

        return (
            parsed.scheme in ("http", "https")
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )

    except ValueError:

        return False


def validate_alias(alias):

    if not isinstance(alias, str):
        return False

    if alias.lower() in RESERVED_ALIASES:
        return False

    return bool(
        re.fullmatch(r"[a-zA-Z0-9_-]{3,30}", alias)
    )
