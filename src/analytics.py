
from src.database import database_session
from src.shortener import is_expired

def get_analytics():

    with database_session() as conn:

        # Retrieve all URLs
        urls = [
            dict(row)
            for row in conn.execute(
                "SELECT * FROM urls"
            ).fetchall()
        ]

        # Summary metrics
        total_links = len(urls)

        total_clicks = sum(
            url["click_count"]
            for url in urls
        )

        active_links = sum(
            1 for url in urls
            if url["is_active"]
            and not is_expired(url)
        )

        disabled_links = sum(
            1 for url in urls
            if not url["is_active"]
        )

        expired_links = sum(
            1 for url in urls
            if url["is_active"]
            and is_expired(url)
        )

        # Daily click trends
        daily_clicks = conn.execute("""
            SELECT
                DATE(clicked_at) AS date,
                COUNT(*) AS clicks
            FROM click_events
            GROUP BY DATE(clicked_at)
            ORDER BY date
        """).fetchall()

        # Top performing URLs
        top_urls = conn.execute("""
            SELECT
                short_code,
                original_url,
                click_count AS clicks
            FROM urls
            ORDER BY click_count DESC, id DESC
            LIMIT 10
        """).fetchall()

        # Referral sources
        referrers = conn.execute("""
            SELECT
                COALESCE(
                    NULLIF(referrer, ''),
                    'Direct / Unknown'
                ) AS source,
                COUNT(*) AS clicks
            FROM click_events
            GROUP BY source
            ORDER BY clicks DESC
            LIMIT 10
        """).fetchall()

        # Hourly click distribution
        hourly_clicks = conn.execute("""
            SELECT
                CAST(
                    STRFTIME('%H', clicked_at)
                    AS INTEGER
                ) AS hour,
                COUNT(*) AS clicks
            FROM click_events
            GROUP BY hour
            ORDER BY hour
        """).fetchall()

        # Daily URL creation trends
        daily_links = conn.execute("""
            SELECT
                DATE(created_at) AS date,
                COUNT(*) AS links
            FROM urls
            GROUP BY DATE(created_at)
            ORDER BY date
        """).fetchall()

    return {

        "summary": {
            "total_links": total_links,
            "total_clicks": total_clicks,
            "active_links": active_links,
            "disabled_links": disabled_links,
            "expired_links": expired_links,
            "average_clicks": round(
                total_clicks / total_links, 2
            ) if total_links else 0
        },

        "daily_clicks": [
            dict(row) for row in daily_clicks
        ],

        "top_urls": [
            dict(row) for row in top_urls
        ],

        "referrers": [
            dict(row) for row in referrers
        ],

        "hourly_clicks": [
            dict(row) for row in hourly_clicks
        ],

        "daily_links": [
            dict(row) for row in daily_links
        ]

    }