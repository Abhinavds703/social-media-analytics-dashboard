# Social Media Analytics Dashboard

A Social Media Analytics Dashboard built using Python, Streamlit, Pandas, and Plotly.

## Features

- KPI totals for followers, likes, comments, and shares
- Platform filters and Plotly charts
- Bundled sample CSV support
- [Xquik X Twitter Scraper](https://github.com/Xquik-dev/x-twitter-scraper)
  or social export CSV upload from the sidebar

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## CSV Input

The dashboard loads `social_media_data.csv` by default. You can also upload a
CSV with columns such as `platform`, `text`, `tweet_text`, `followers`, `likes`,
`like_count`, `comments`, `reply_count`, `shares`, `retweet_count`, or
`quote_count`. CamelCase Xquik fields such as `authorFollowers`, `likeCount`,
`replyCount`, `retweetCount`, and `quoteCount` also work.

Export Xquik results to CSV, upload the file from the sidebar, and use the
platform filter to compare engagement metrics. Xquik rows use the `X (Twitter)`
platform label and exclude diagnostic rows. Reposts and quotes combine into the
Shares metric.

Uploads accept up to 10 MiB, 100,000 rows, and 500 columns. Invalid files show
an actionable error. Empty filter selections display an instruction instead of
failing the dashboard.

Xquik is an independent third-party service. Not affiliated with X Corp. "Twitter" and "X" are trademarks of X Corp.
