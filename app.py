
import io

import qrcode
import streamlit as st

from src.api_client import (
    check_health,
    create_short_url,
    fetch_urls,
    fetch_cache_stats
)


# Page configuration
st.set_page_config(
    page_title="TinyLink | URL Shortener",
    page_icon="🔗",
    layout="wide"
)


# Custom CSS
st.markdown("""
<style>

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    [data-testid="stMetric"] {
        background-color: #151E30;
        border: 1px solid #263449;
        border-radius: 12px;
        padding: 20px;
        color: #F1F5F9;
    }

    [data-testid="stMetricValue"] {
        color: #A5B4FC;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }

    .hero-title {
        font-size: 42px;
        font-weight: 800;
        color: #A5B4FC;
    }

    .hero-subtitle {
        color: #94A3B8;
        font-size: 17px;
        margin-bottom: 24px;
    }

</style>
""", unsafe_allow_html=True)


# Sidebar
with st.sidebar:

    st.title("🔗 TinyLink")

    st.caption("URL Shortening Platform")

    st.divider()

    health = check_health()

    if health["success"]:
        st.success("Backend online")
    else:
        st.error("Backend offline")

    st.divider()

    st.markdown("### Technology Stack")

    st.markdown("""
    - Python
    - Flask REST API
    - SQLite
    - SHA-256
    - LRU Cache
    - Streamlit
    """)

    st.divider()

    st.caption("TinyLink v1.0.0")


# Main header
st.markdown(
    '<div class="hero-title">TinyLink</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="hero-subtitle">'
    'Shorten, manage and analyze your links.'
    '</div>',
    unsafe_allow_html=True
)


# Check backend connection
if not health["success"]:

    st.error(
        "Cannot connect to Flask. "
        "Start the backend using python api.py"
    )

    st.stop()


# Fetch dashboard data
url_response = fetch_urls()

cache_response = fetch_cache_stats()


if not url_response["success"]:
    st.warning(
        f"Unable to fetch URLs: {url_response['error']}"
    )


if not cache_response["success"]:
    st.warning(
        f"Cache statistics unavailable: "
        f"{cache_response['error']}"
    )


urls = (
    url_response["data"]["urls"]
    if url_response["success"]
    else []
)


cache_stats = (
    cache_response["data"]
    if cache_response["success"]
    else {}
)


# Calculate dashboard metrics
total_links = len(urls)

total_clicks = sum(
    url["click_count"] for url in urls
)

active_links = sum(
    1 for url in urls
    if url["is_active"] and not url["is_expired"]
)

hit_rate = cache_stats.get("hit_rate", 0)


# Dashboard metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Links",
    total_links if url_response["success"] else "N/A"
)

col2.metric(
    "Total Clicks",
    total_clicks if url_response["success"] else "N/A"
)

col3.metric(
    "Active Links",
    active_links if url_response["success"] else "N/A"
)

col4.metric(
    "Cache Hit Rate",
    f"{hit_rate:.1f}%" if cache_response["success"] else "N/A"
)


st.divider()


# URL shortening form
st.subheader("Create a Short URL")

with st.container(border=True):

    with st.form("shorten_form"):

        original_url = st.text_input(
            "Destination URL",
            placeholder="https://example.com/long-url"
        )

        col1, col2 = st.columns(2)

        with col1:

            custom_alias = st.text_input(
                "Custom Alias (Optional)",
                placeholder="myportfolio"
            )

        with col2:

            expiry_option = st.selectbox(
                "Expiration",
                [
                    "Never expires",
                    "1 day",
                    "7 days",
                    "30 days",
                    "90 days",
                    "365 days"
                ]
            )

        submitted = st.form_submit_button(
            "Generate Short URL",
            type="primary",
            use_container_width=True
        )


# Handle URL creation
if submitted:

    st.session_state.pop("generated_url", None)

    expiry_mapping = {
        "Never expires": None,
        "1 day": 1,
        "7 days": 7,
        "30 days": 30,
        "90 days": 90,
        "365 days": 365
    }

    if not original_url.strip():

        st.error("Please enter a valid URL.")

    else:

        with st.spinner("Generating short URL..."):

            result = create_short_url(
                original_url.strip(),
                custom_alias.strip() or None,
                expiry_mapping[expiry_option]
            )

        if result["success"]:

            st.session_state["generated_url"] = (
                result["data"]
            )

            st.rerun()

        else:

            st.error(result["error"])


# Display generated URL
if "generated_url" in st.session_state:

    result = st.session_state["generated_url"]

    short_url = result["short_url"]

    st.divider()

    st.subheader("Your Shortened URL")

    if result.get("is_duplicate"):

        st.info("Existing shortened URL retrieved.")

    else:

        st.success("Short URL generated successfully!")

    left, right = st.columns([3, 1])

    with left:

        st.code(
            short_url,
            language=None
        )

        st.link_button(
            "Open Short URL",
            short_url,
            use_container_width=True
        )

        st.write(
            "**Original URL:**",
            result["original_url"]
        )

        st.write(
            "**Short Code:**",
            result["short_code"]
        )

        st.write(
            "**Expiration (UTC):**",
            result["expires_at"] or "Never"
        )

        st.write(
            "**Original Length:**",
            len(result["original_url"]),
            "characters"
        )

        st.write(
            "**Short URL Length:**",
            len(short_url),
            "characters"
        )

    with right:

        st.markdown("### QR Code")

        qr = qrcode.make(short_url)

        buffer = io.BytesIO()

        qr.save(
            buffer,
            format="PNG"
        )

        qr_bytes = buffer.getvalue()

        st.image(
            qr_bytes,
            width=180
        )

        st.download_button(
            label="Download QR Code",
            data=qr_bytes,
            file_name=f"{result['short_code']}_qr.png",
            mime="image/png",
            use_container_width=True
        )


st.divider()


# Cache performance
st.subheader("Cache Performance")

if cache_response["success"]:

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Cache Hits",
        cache_stats.get("hits", 0)
    )

    c2.metric(
        "Cache Misses",
        cache_stats.get("misses", 0)
    )

    c3.metric(
        "Cache Size",
        cache_stats.get("size", 0)
    )

    c4.metric(
        "Evictions",
        cache_stats.get("evictions", 0)
    )

    st.progress(
        min(max(hit_rate / 100, 0.0), 1.0),
        text=f"Cache hit rate: {hit_rate:.1f}%"
    )

else:

    st.info("Cache metrics are currently unavailable.")


if st.button("Refresh Dashboard"):

    st.rerun()


st.divider()


# Footer
st.caption(
    "TinyLink | Python · Flask · SQLite · "
    "SHA-256 · LRU Cache"
)
