import os
from pathlib import Path

import pandas as pd

MAX_CSV_BYTES = 10 * 1024 * 1024
MAX_CSV_ROWS = 100_000
MAX_CSV_COLUMNS = 500
MAX_PLATFORM_LENGTH = 100
MAX_TEXT_LENGTH = 25_000
MAX_SAFE_COUNT = 9_007_199_254_740_991
DEFAULT_PLATFORM = "Uploaded CSV"
X_PLATFORM = "X (Twitter)"

TEXT_COLUMNS = ("text", "tweet_text", "full_text", "caption", "content", "post")
PLATFORM_COLUMNS = ("platform",)
GENERIC_PLATFORM_COLUMNS = (*PLATFORM_COLUMNS, "source")
FOLLOWER_COLUMNS = ("followers", "follower_count", "author_followers")
LIKE_COLUMNS = ("likes", "like_count", "favorite_count")
COMMENT_COLUMNS = ("comments", "comment_count", "reply_count", "replies")
SHARE_COLUMNS = ("shares", "share_count", "reposts", "repost_count")
RETWEET_COLUMNS = ("retweet_count",)
QUOTE_COLUMNS = ("quote_count",)
RESULT_TYPE_COLUMNS = ("result_type",)
X_EXPORT_MARKER_COLUMNS = (
    "result_type",
    "tweet_url",
    "twitter_url",
    "author_username",
    "author_followers",
    "source_tweet_id",
    "conversation_id",
    "is_note_tweet",
)
METRIC_COLUMNS = ("Followers", "Likes", "Comments", "Shares")


class SocialDataError(ValueError):
    pass


def column_key(value):
    return "".join(
        character for character in str(value).casefold() if character.isalnum()
    )


def first_available_column(dataframe, candidates):
    columns = {}
    for column in dataframe.columns:
        key = column_key(column)
        if key and key not in columns:
            columns[key] = column
    for candidate in candidates:
        column = columns.get(column_key(candidate))
        if column is not None:
            return column
    return None


def numeric_column(dataframe, candidates):
    column = first_available_column(dataframe, candidates)
    if column is None:
        return pd.Series([0] * len(dataframe), index=dataframe.index)
    return (
        pd.to_numeric(dataframe[column], errors="coerce")
        .replace([float("inf"), float("-inf")], 0)
        .fillna(0)
        .clip(lower=0, upper=MAX_SAFE_COUNT)
    )


def source_size(source):
    if isinstance(source, (str, os.PathLike)):
        return Path(source).stat().st_size
    size = getattr(source, "size", None)
    if isinstance(size, int):
        return size
    getbuffer = getattr(source, "getbuffer", None)
    if callable(getbuffer):
        return getbuffer().nbytes
    return None


def read_social_csv(
    source,
    *,
    max_bytes=MAX_CSV_BYTES,
    max_rows=MAX_CSV_ROWS,
    max_columns=MAX_CSV_COLUMNS,
):
    try:
        size = source_size(source)
        if size is not None and size > max_bytes:
            raise SocialDataError(
                f"CSV is too large. Upload a file up to {max_bytes // (1024 * 1024)} MiB."
            )
        seek = getattr(source, "seek", None)
        if callable(seek):
            seek(0)
        dataframe = pd.read_csv(source, nrows=max_rows + 1)
    except SocialDataError:
        raise
    except (OSError, UnicodeError, ValueError) as error:
        raise SocialDataError(
            "CSV could not be read. Upload a valid UTF-8 CSV file."
        ) from error

    if len(dataframe) > max_rows:
        raise SocialDataError(
            f"CSV has too many rows. Upload at most {max_rows:,} rows."
        )
    if len(dataframe.columns) > max_columns:
        raise SocialDataError(
            f"CSV has too many columns. Upload at most {max_columns:,} columns."
        )
    return dataframe


def is_x_export(dataframe):
    return first_available_column(dataframe, X_EXPORT_MARKER_COLUMNS) is not None


def without_diagnostic_rows(dataframe):
    result_type_column = first_available_column(dataframe, RESULT_TYPE_COLUMNS)
    if result_type_column is None:
        return dataframe
    result_types = (
        dataframe[result_type_column]
        .astype("string")
        .fillna("")
        .str.strip()
        .str.casefold()
    )
    return dataframe.loc[result_types != "diagnostic"]


def platform_column(dataframe, x_export):
    candidates = PLATFORM_COLUMNS if x_export else GENERIC_PLATFORM_COLUMNS
    column = first_available_column(dataframe, candidates)
    fallback = X_PLATFORM if x_export else DEFAULT_PLATFORM
    if column is None:
        return pd.Series([fallback] * len(dataframe), index=dataframe.index)
    values = (
        dataframe[column]
        .astype("string")
        .fillna("")
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
    return values.mask(values == "", fallback).str.slice(stop=MAX_PLATFORM_LENGTH)


def share_column(dataframe):
    if first_available_column(dataframe, SHARE_COLUMNS) is not None:
        return numeric_column(dataframe, SHARE_COLUMNS)
    combined = numeric_column(dataframe, RETWEET_COLUMNS) + numeric_column(
        dataframe, QUOTE_COLUMNS
    )
    return combined.clip(upper=MAX_SAFE_COUNT)


def normalize_social_data(dataframe):
    dataframe = without_diagnostic_rows(dataframe)
    text_column = first_available_column(dataframe, TEXT_COLUMNS)
    x_export = is_x_export(dataframe)

    normalized = pd.DataFrame(index=dataframe.index)
    normalized["Platform"] = platform_column(dataframe, x_export)
    normalized["Followers"] = numeric_column(dataframe, FOLLOWER_COLUMNS)
    normalized["Likes"] = numeric_column(dataframe, LIKE_COLUMNS)
    normalized["Comments"] = numeric_column(dataframe, COMMENT_COLUMNS)
    normalized["Shares"] = share_column(dataframe)
    if text_column is not None:
        normalized["Text"] = (
            dataframe[text_column]
            .astype("string")
            .fillna("")
            .str.slice(stop=MAX_TEXT_LENGTH)
        )
    return normalized


def summarize_platforms(dataframe):
    if dataframe.empty:
        return pd.DataFrame(columns=("Platform", *METRIC_COLUMNS))
    working = dataframe.loc[:, ("Platform", *METRIC_COLUMNS)].copy()
    for column in METRIC_COLUMNS:
        working[column] = working[column].astype("float64")
    summary = working.groupby("Platform", as_index=False, sort=False)[
        list(METRIC_COLUMNS)
    ].sum()
    for column in METRIC_COLUMNS:
        summary[column] = summary[column].clip(upper=MAX_SAFE_COUNT)
    return summary


def display_count(value):
    count = float(value)
    return int(count) if count.is_integer() else count


def metric_total(dataframe, column):
    if dataframe.empty:
        return 0
    return display_count(
        min(float(dataframe[column].astype("float64").sum()), MAX_SAFE_COUNT)
    )


def top_platform(dataframe):
    if dataframe.empty:
        return None
    return dataframe.loc[dataframe["Followers"].idxmax()]
