import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Social Media Analytics", layout="wide")

st.title("📊 Social Media Analytics Dashboard")

# DATA
data = {
    "Platform": ["Instagram", "YouTube", "LinkedIn", "Twitter", "Facebook"],
    "Followers": [12000, 25000, 5000, 8000, 15000],
    "Likes": [4500, 8200, 1800, 2600, 5000],
    "Comments": [320, 540, 120, 210, 400],
    "Shares": [150, 300, 60, 90, 180]
}

df = pd.DataFrame(data)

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
top = df.loc[df["Followers"].idxmax()]
st.subheader("🏆 Top Performing Platform")
st.info(f"{top['Platform']} - {top['Followers']} Followers")

# TABLE
st.subheader("Dataset")
st.dataframe(filtered)