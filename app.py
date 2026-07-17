import streamlit as st
import pandas as pd
import plotly.express as px

from social_data import normalize_social_data, top_platform

st.set_page_config(page_title="Social Media Analytics", layout="wide")

st.title("📊 Social Media Analytics Dashboard")

uploaded_file = st.sidebar.file_uploader(
    "Upload Xquik or social export CSV",
    type=["csv"],
    help="Supports platform, text, tweet_text, followers, likes, like_count, comments, reply_count, shares, retweet_count, and quote_count columns.",
)

if uploaded_file is not None:
    df = normalize_social_data(pd.read_csv(uploaded_file))
else:
    df = normalize_social_data(pd.read_csv("social_media_data.csv"))

st.success("Data Loaded Successfully ✅")

# FILTER
platform = st.sidebar.multiselect(
    "Select Platform", df["Platform"], default=df["Platform"]
)

filtered = df[df["Platform"].isin(platform)]

# KPI
col1, col2, col3, col4 = st.columns(4)

col1.metric("Followers", filtered["Followers"].sum())
col2.metric("Likes", filtered["Likes"].sum())
col3.metric("Comments", filtered["Comments"].sum())
col4.metric("Shares", filtered["Shares"].sum())

# CHARTS
st.subheader("Followers Analysis")
top = top_platform(filtered)
if top is None:
    st.info("Select at least one platform to display charts and rankings.")
else:
    fig1 = px.bar(filtered, x="Platform", y="Followers", color="Platform")
    st.plotly_chart(fig1, use_container_width=True)

    st.subheader("Likes Distribution")
    fig2 = px.pie(filtered, names="Platform", values="Likes")
    st.plotly_chart(fig2, use_container_width=True)

    # TOP PLATFORM
    st.subheader("🏆 Top Performing Platform")
    st.info(f"{top['Platform']} - {top['Followers']} Followers")

# TABLE
st.subheader("Dataset")
st.dataframe(filtered)
