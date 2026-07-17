import pandas as pd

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
    text_column = first_available_column(dataframe, TEXT_COLUMNS)
    platform_column = first_available_column(dataframe, PLATFORM_COLUMNS)

    normalized = pd.DataFrame(index=dataframe.index)
    if platform_column is None:
        normalized["Platform"] = "Uploaded CSV"
    else:
        normalized["Platform"] = dataframe[platform_column].fillna("Uploaded CSV")
    normalized["Followers"] = numeric_column(dataframe, FOLLOWER_COLUMNS)
    normalized["Likes"] = numeric_column(dataframe, LIKE_COLUMNS)
    normalized["Comments"] = numeric_column(dataframe, COMMENT_COLUMNS)
    normalized["Shares"] = numeric_column(dataframe, SHARE_COLUMNS)
    if text_column is not None:
        normalized["Text"] = dataframe[text_column].fillna("").astype(str)
    return normalized


def top_platform(dataframe):
    if dataframe.empty:
        return None
    return dataframe.loc[dataframe["Followers"].idxmax()]
