
import pandas as pd
import streamlit as st

from src.api_client import (
    fetch_urls,
    update_url_status,
    remove_url
)

st.set_page_config(
    page_title="TinyLink | Manage URLs",
    page_icon="🔗",
    layout="wide"
)

st.title("Manage URLs")

st.caption(
    "Search, monitor and manage your shortened links."
)

# Display previous operation result
if "manage_message" in st.session_state:

    st.success(
        st.session_state.pop("manage_message")
    )

# Fetch URLs
response = fetch_urls()

if not response["success"]:

    st.error(response["error"])

    st.stop()

urls = response["data"]["urls"]

if not urls:

    st.info("No shortened URLs available.")

    st.stop()

df = pd.DataFrame(urls)

# Determine current URL status
def get_status(row):

    if not row["is_active"]:
        return "Disabled"

    if row["is_expired"]:
        return "Expired"

    return "Active"

df["status"] = df.apply(
    get_status,
    axis=1
)

# Dashboard metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Links",
    len(df)
)

col2.metric(
    "Active Links",
    int((df["status"] == "Active").sum())
)

col3.metric(
    "Disabled / Expired",
    int((df["status"] != "Active").sum())
)

col4.metric(
    "Total Clicks",
    int(df["click_count"].sum())
)

st.divider()

# Search and filter
col1, col2, col3 = st.columns([2, 1, 1])

with col1:

    search = st.text_input(
        "Search URLs",
        placeholder="Search by URL or alias..."
    )

with col2:

    status_filter = st.selectbox(
        "Filter by status",
        [
            "All",
            "Active",
            "Disabled",
            "Expired"
        ]
    )

with col3:

    sort_option = st.selectbox(
        "Sort by",
        [
            "Newest",
            "Oldest",
            "Most Clicked",
            "Least Clicked"
        ]
    )

filtered_df = df.copy()

# Apply search
if search:

    filtered_df = filtered_df[
        filtered_df["original_url"].str.contains(
            search,
            case=False,
            regex=False,
            na=False
        )
        |
        filtered_df["short_code"].str.contains(
            search,
            case=False,
            regex=False,
            na=False
        )
    ]

# Apply status filter
if status_filter != "All":

    filtered_df = filtered_df[
        filtered_df["status"] == status_filter
    ]

# Apply sorting
if sort_option == "Newest":

    filtered_df = filtered_df.sort_values(
        "id",
        ascending=False
    )

elif sort_option == "Oldest":

    filtered_df = filtered_df.sort_values(
        "id",
        ascending=True
    )

elif sort_option == "Most Clicked":

    filtered_df = filtered_df.sort_values(
        "click_count",
        ascending=False
    )

else:

    filtered_df = filtered_df.sort_values(
        "click_count",
        ascending=True
    )

st.caption(
    f"Showing {len(filtered_df)} of {len(df)} links"
)

# Display URL table
display_columns = [
    "short_code",
    "short_url",
    "original_url",
    "click_count",
    "status",
    "created_at",
    "expires_at"
]

st.dataframe(
    filtered_df[display_columns],
    column_config={
        "short_code": "Short Code",
        "short_url": st.column_config.LinkColumn(
            "Short URL"
        ),
        "original_url": st.column_config.LinkColumn(
            "Destination"
        ),
        "click_count": "Clicks",
        "status": "Status",
        "created_at": "Created At (UTC)",
        "expires_at": "Expires At (UTC)"
    },
    hide_index=True,
    use_container_width=True
)

# Export CSV
csv_data = filtered_df[
    display_columns
].to_csv(index=False).encode("utf-8")

st.download_button(
    label="Export URLs as CSV",
    data=csv_data,
    file_name="tinylink_urls.csv",
    mime="text/csv"
)

st.divider()

# Manage selected URL
st.subheader("Manage Individual Link")

if filtered_df.empty:

    st.info("No matching links.")

    st.stop()

selected_code = st.selectbox(
    "Select a short code",
    filtered_df["short_code"].tolist()
)

selected = df[
    df["short_code"] == selected_code
].iloc[0]

with st.container(border=True):

    st.write(
        "**Original URL:**",
        selected["original_url"]
    )

    st.code(
        selected["short_url"],
        language=None
    )

    st.write(
        "**Status:**",
        selected["status"]
    )

    st.write(
        "**Total Clicks:**",
        selected["click_count"]
    )

    st.write(
        "**Expiration:**",
        selected["expires_at"] or "Never"
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.link_button(
            "Open Link",
            selected["short_url"],
            use_container_width=True,
            disabled=selected["status"] != "Active"
        )

    with col2:

        current_status = bool(
            selected["is_active"]
        )

        button_label = (
            "Disable Link"
            if current_status
            else "Enable Link"
        )

        if st.button(
            button_label,
            use_container_width=True
        ):

            result = update_url_status(
                selected_code,
                not current_status
            )

            if result["success"]:

                st.session_state["manage_message"] = (
                    "Link status updated successfully."
                )

                st.rerun()

            else:

                st.error(result["error"])

    with col3:

        confirm = st.checkbox(
            "Confirm deletion",
            key=f"delete_{selected_code}"
        )

        if st.button(
            "Delete Link",
            type="primary",
            disabled=not confirm,
            use_container_width=True
        ):

            result = remove_url(selected_code)

            if result["success"]:

                st.session_state["manage_message"] = (
                    "Link deleted successfully."
                )

                st.rerun()

            else:

                st.error(result["error"])

st.divider()

st.caption("TinyLink | URL Management")