
from src.database import initialize_database

from src.shortener import (
    shorten_url,
    resolve_url,
    get_all_urls
)


initialize_database()


# Test 1: Generate short URL
result = shorten_url(
    "https://www.google.com"
)

print("\nShort URL:")
print(result)


# Test 2: Duplicate URL
duplicate = shorten_url(
    "https://www.google.com"
)

print("\nDuplicate URL:")
print(duplicate)


# Test 3: Custom alias
try:

    custom = shorten_url(
        "https://github.com",
        custom_alias="mygithub"
    )

    print("\nCustom URL:")
    print(custom)

except ValueError as error:

    print(error)


# Test 4: Expiration
expiring = shorten_url(
    "https://www.python.org",
    expiry_days=7
)

print("\nExpiring URL:")
print(expiring)


# Test 5: Resolve URL
redirect_result = resolve_url(
    result["short_code"]
)

print("\nRedirect result:")
print(redirect_result)


# Test 6: Display all URLs
print("\nAll URLs:")

for url in get_all_urls():

    print(url)
