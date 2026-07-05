# Social Media Analytics Dashboard

A Social Media Analytics Dashboard built using Python, Streamlit, Pandas, and Plotly.

## Features

- KPI totals for followers, likes, comments, and shares
- Platform filters and Plotly charts
- Bundled sample CSV support
- Xquik or social export CSV upload from the sidebar

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## CSV Input

The dashboard loads `social_media_data.csv` by default. You can also upload a
CSV with columns such as `platform`, `text`, `tweet_text`, `followers`, `likes`,
`like_count`, `comments`, `reply_count`, `shares`, `retweet_count`, or
`quote_count`.
