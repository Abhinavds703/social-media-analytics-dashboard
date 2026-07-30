from pathlib import Path

import plotly.express as px
import streamlit as st

from social_data import (
    MAX_CSV_BYTES,
    SocialDataError,
    display_count,
    metric_total,
    normalize_social_data,
    read_social_csv,
    summarize_platforms,
    top_platform,
)

st.set_page_config(page_title="Social Media Analytics", layout="wide")

st.title("📊 Social Media Analytics Dashboard")

uploaded_file = st.sidebar.file_uploader(
    "Upload Xquik or social export CSV",
    type=["csv"],
    help=(
        "Supports Xquik camelCase or snake_case fields and common social exports. "
        f"Maximum size: {MAX_CSV_BYTES // (1024 * 1024)} MiB."
    ),
)

csv_source = (
    uploaded_file
    if uploaded_file is not None
    else Path(__file__).with_name("social_media_data.csv")
)
try:
    df = normalize_social_data(read_social_csv(csv_source))
except SocialDataError as error:
    st.error(str(error))
    st.stop()

if df.empty:
    st.warning("No social post rows found. Upload a CSV that contains data rows.")
    st.stop()

st.success("Data Loaded Successfully ✅")

# FILTER
platform_options = df["Platform"].drop_duplicates().tolist()
platform = st.sidebar.multiselect(
    "Select Platform", platform_options, default=platform_options
)

filtered = df[df["Platform"].isin(platform)]
platform_summary = summarize_platforms(filtered)

# KPI
col1, col2, col3, col4 = st.columns(4)

col1.metric("Followers", metric_total(filtered, "Followers"))
col2.metric("Likes", metric_total(filtered, "Likes"))
col3.metric("Comments", metric_total(filtered, "Comments"))
col4.metric("Shares", metric_total(filtered, "Shares"))

# CHARTS
st.subheader("Followers Analysis")
top = top_platform(platform_summary)
if top is None:
    st.info("Select at least one platform to display charts and rankings.")
else:
    fig1 = px.bar(
        platform_summary,
        x="Platform",
        y="Followers",
        color="Platform",
    )
    st.plotly_chart(fig1, width="stretch")

    st.subheader("Likes Distribution")
    fig2 = px.pie(platform_summary, names="Platform", values="Likes")
    st.plotly_chart(fig2, width="stretch")

    # TOP PLATFORM
    st.subheader("🏆 Top Performing Platform")
    st.info(f"{top['Platform']} - {display_count(top['Followers'])} Followers")

# TABLE
st.subheader("Dataset")
st.dataframe(filtered)
