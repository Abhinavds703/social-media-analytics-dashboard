import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Social Media Analytics", layout="wide")

st.title("📊 Social Media Analytics Dashboard")

TEXT_COLUMNS = ("text", "tweet_text", "full_text", "caption", "content", "post")
PLATFORM_COLUMNS = ("platform", "source")
FOLLOWER_COLUMNS = ("followers", "follower_count")
LIKE_COLUMNS = ("likes", "like_count", "favorite_count")
COMMENT_COLUMNS = ("comments", "comment_count", "reply_count", "replies")
SHARE_COLUMNS = ("shares", "retweet_count", "quote_count", "reposts")


def first_available_column(dataframe, candidates):
    columns = {str(column).strip().lower(): column for column in dataframe.columns}
    for candidate in candidates:
        if candidate in columns:
            return columns[candidate]
    return None


def numeric_column(dataframe, candidates):
    column = first_available_column(dataframe, candidates)
    if column is None:
        return pd.Series([0] * len(dataframe), index=dataframe.index)
    return pd.to_numeric(dataframe[column], errors="coerce").fillna(0)


def normalize_social_data(dataframe):
    dataframe = dataframe.copy()
    text_column = first_available_column(dataframe, TEXT_COLUMNS)
    platform_column = first_available_column(dataframe, PLATFORM_COLUMNS)

    normalized = pd.DataFrame(index=dataframe.index)
    normalized["Platform"] = dataframe[platform_column] if platform_column else "Xquik"
    normalized["Followers"] = numeric_column(dataframe, FOLLOWER_COLUMNS)
    normalized["Likes"] = numeric_column(dataframe, LIKE_COLUMNS)
    normalized["Comments"] = numeric_column(dataframe, COMMENT_COLUMNS)
    normalized["Shares"] = numeric_column(dataframe, SHARE_COLUMNS)
    if text_column:
        normalized["Text"] = dataframe[text_column].astype(str)
    return normalized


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
    "Select Platform",
    df["Platform"],
    default=df["Platform"]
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
fig1 = px.bar(filtered, x="Platform", y="Followers", color="Platform")
st.plotly_chart(fig1, use_container_width=True)

st.subheader("Likes Distribution")
fig2 = px.pie(filtered, names="Platform", values="Likes")
st.plotly_chart(fig2, use_container_width=True)

# TOP PLATFORM
top = filtered.loc[filtered["Followers"].idxmax()]
st.subheader("🏆 Top Performing Platform")
st.info(f"{top['Platform']} - {top['Followers']} Followers")

# TABLE
st.subheader("Dataset")
st.dataframe(filtered)
