
import pandas as pd
import plotly.express as px
import streamlit as st

from src.api_client import (
    fetch_analytics,
    fetch_cache_stats,
    clear_cache
)

st.set_page_config(
    page_title="TinyLink | Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("TinyLink Analytics")

st.caption(
    "Analyze link performance, engagement "
    "and cache efficiency."
)

if st.button("Refresh Analytics"):

    st.rerun()

# Fetch analytics data
response = fetch_analytics()

if not response["success"]:

    st.error(response["error"])

    st.stop()

data = response["data"]

summary = data["summary"]

# KPI metrics
c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Total Links",
    summary["total_links"]
)

c2.metric(
    "Total Clicks",
    summary["total_clicks"]
)

c3.metric(
    "Active Links",
    summary["active_links"]
)

c4.metric(
    "Expired Links",
    summary["expired_links"]
)

c5.metric(
    "Avg. Clicks / Link",
    summary["average_clicks"]
)

st.divider()

# Chart configuration
COLORS = [
    "#818CF8",
    "#2DD4BF",
    "#F59E0B",
    "#F472B6",
    "#38BDF8"
]

def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#151E30",
        font_color="#F1F5F9",
        margin=dict(
            l=20,
            r=20,
            t=50,
            b=20
        ),
        height=350
    )

    return fig

# Daily click trends
st.subheader("Click Performance Over Time")

daily_df = pd.DataFrame(
    data["daily_clicks"]
)

if not daily_df.empty:

    daily_df["date"] = pd.to_datetime(
        daily_df["date"]
    )

    daily_df = (
        daily_df.set_index("date")
        .asfreq("D", fill_value=0)
        .reset_index()
    )

    fig = px.area(
        daily_df,
        x="date",
        y="clicks",
        markers=True,
        color_discrete_sequence=COLORS,
        labels={
            "date": "Date (UTC)",
            "clicks": "Total Clicks"
        }
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

else:

    st.info("No click events recorded yet.")

# Top URLs and status distribution
left, right = st.columns(2)

with left:

    st.subheader("Top Performing URLs")

    top_df = pd.DataFrame(
        data["top_urls"]
    )

    if not top_df.empty:

        fig = px.bar(
            top_df,
            x="clicks",
            y="short_code",
            orientation="h",
            color_discrete_sequence=COLORS,
            hover_data=["original_url"],
            labels={
                "short_code": "Short Code",
                "clicks": "Clicks"
            }
        )

        fig.update_yaxes(
            autorange="reversed"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    else:

        st.info("No URLs available.")

with right:

    st.subheader("Link Status Distribution")

    status_df = pd.DataFrame({

        "status": [
            "Active",
            "Disabled",
            "Expired"
        ],

        "count": [
            summary["active_links"],
            summary["disabled_links"],
            summary["expired_links"]
        ]
    })

    if summary["total_links"] > 0:

        fig = px.pie(
            status_df,
            names="status",
            values="count",
            hole=0.65,
            color="status",
            color_discrete_map={
                "Active": "#2DD4BF",
                "Disabled": "#F472B6",
                "Expired": "#F59E0B"
            }
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    else:

        st.info("No URL status data available.")

# Hourly activity and referral sources
left, right = st.columns(2)

with left:

    st.subheader("Hourly Click Activity")

    hourly_df = pd.DataFrame(
        data["hourly_clicks"]
    )

    if not hourly_df.empty:

        all_hours = pd.DataFrame({
            "hour": range(24)
        })

        hourly_df = all_hours.merge(
            hourly_df,
            on="hour",
            how="left"
        ).fillna(0)

        fig = px.bar(
            hourly_df,
            x="hour",
            y="clicks",
            color_discrete_sequence=COLORS,
            labels={
                "hour": "Hour of Day (UTC)",
                "clicks": "Clicks"
            }
        )

        fig.update_xaxes(dtick=2)

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    else:

        st.info("No hourly activity recorded.")

with right:

    st.subheader("Top Referral Sources")

    referral_df = pd.DataFrame(
        data["referrers"]
    )

    if not referral_df.empty:

        fig = px.bar(
            referral_df,
            x="clicks",
            y="source",
            orientation="h",
            color_discrete_sequence=["#2DD4BF"]
        )

        fig.update_yaxes(
            autorange="reversed"
        )

        st.plotly_chart(
            style_chart(fig),
            use_container_width=True
        )

    else:

        st.info("No referral data available.")

# URL creation trend
st.subheader("URL Creation Trend")

creation_df = pd.DataFrame(
    data["daily_links"]
)

if not creation_df.empty:

    creation_df["date"] = pd.to_datetime(
        creation_df["date"]
    )

    creation_df = (
        creation_df.set_index("date")
        .asfreq("D", fill_value=0)
        .reset_index()
    )

    fig = px.line(
        creation_df,
        x="date",
        y="links",
        markers=True,
        color_discrete_sequence=["#38BDF8"],
        labels={
            "date": "Date (UTC)",
            "links": "URLs Created"
        }
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

else:

    st.info("No URL creation data available.")

st.divider()

# Cache analytics
st.subheader("LRU Cache Analytics")

cache_response = fetch_cache_stats()

if cache_response["success"]:

    cache = cache_response["data"]

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Cache Hits",
        cache["hits"]
    )

    c2.metric(
        "Cache Misses",
        cache["misses"]
    )

    c3.metric(
        "Hit Rate",
        f"{cache['hit_rate']:.2f}%"
    )

    c4.metric(
        "Evictions",
        cache["evictions"]
    )

    left, right = st.columns(2)

    with left:

        cache_df = pd.DataFrame({

            "type": [
                "Hits",
                "Misses"
            ],

            "count": [
                cache["hits"],
                cache["misses"]
            ]
        })

        if cache["total_requests"] > 0:

            fig = px.pie(
                cache_df,
                names="type",
                values="count",
                hole=0.65,
                color="type",
                color_discrete_map={
                    "Hits": "#2DD4BF",
                    "Misses": "#F59E0B"
                },
                title="Cache Hit vs Miss"
            )

            st.plotly_chart(
                style_chart(fig),
                use_container_width=True
            )

        else:

            st.info("No cache requests yet.")

    with right:

        st.markdown("### Cache Capacity")

        utilization = (
            cache["size"] / cache["capacity"]
        )

        st.progress(
            min(utilization, 1.0)
        )

        st.write(
            f"{cache['size']} / "
            f"{cache['capacity']} entries"
        )

        st.write(
            f"Utilization: "
            f"{utilization * 100:.2f}%"
        )

        confirm_clear = st.checkbox(
            "Confirm cache reset"
        )

        if st.button(
            "Clear Cache",
            disabled=not confirm_clear
        ):

            result = clear_cache()

            if result["success"]:

                st.rerun()

            else:

                st.error(result["error"])

else:

    st.warning(
        "Cache analytics unavailable: "
        + cache_response["error"]
    )

st.divider()

# Export analytics
st.subheader("Export Analytics")

if not daily_df.empty:

    st.download_button(
        "Download Daily Click Report",
        data=daily_df.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="daily_clicks.csv",
        mime="text/csv"
    )

st.caption("TinyLink | Analytics Dashboard")