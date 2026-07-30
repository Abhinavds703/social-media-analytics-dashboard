import unittest
from io import BytesIO

import pandas as pd

from social_data import (
    MAX_PLATFORM_LENGTH,
    MAX_SAFE_COUNT,
    SocialDataError,
    metric_total,
    normalize_social_data,
    read_social_csv,
    summarize_platforms,
    top_platform,
)


class SocialDataTests(unittest.TestCase):
    def test_xquik_columns_are_normalized_without_false_platform_labeling(self):
        result = normalize_social_data(
            pd.DataFrame(
                {
                    "tweet_text": ["Launch"],
                    "like_count": ["12"],
                    "reply_count": ["invalid"],
                    "retweet_count": [3],
                }
            )
        )

        self.assertEqual(result.loc[0, "Platform"], "Uploaded CSV")
        self.assertEqual(result.loc[0, "Text"], "Launch")
        self.assertEqual(result.loc[0, "Likes"], 12)
        self.assertEqual(result.loc[0, "Comments"], 0)
        self.assertEqual(result.loc[0, "Shares"], 3)

    def test_camel_case_xquik_rows_use_x_platform_and_all_metrics(self):
        result = normalize_social_data(
            pd.DataFrame(
                {
                    "source": ["Twitter Web App"],
                    "text": ["Launch"],
                    "authorFollowers": [100],
                    "likeCount": [12],
                    "replyCount": [3],
                    "retweetCount": [4],
                    "quoteCount": [2],
                }
            )
        )

        self.assertEqual(result.loc[0, "Platform"], "X (Twitter)")
        self.assertEqual(result.loc[0, "Followers"], 100)
        self.assertEqual(result.loc[0, "Likes"], 12)
        self.assertEqual(result.loc[0, "Comments"], 3)
        self.assertEqual(result.loc[0, "Shares"], 6)

    def test_diagnostic_rows_and_unsafe_values_are_sanitized(self):
        result = normalize_social_data(
            pd.DataFrame(
                {
                    "result_type": ["diagnostic", "tweet"],
                    "platform": ["ignored", " "],
                    "followers": [1, float("inf")],
                    "likes": [1, -4],
                    "comments": [1, "nan"],
                    "shares": [1, 10**30],
                    "text": ["ignored", "x" * 30_000],
                }
            )
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result.iloc[0]["Platform"], "X (Twitter)")
        self.assertEqual(result.iloc[0]["Followers"], 0)
        self.assertEqual(result.iloc[0]["Likes"], 0)
        self.assertEqual(result.iloc[0]["Comments"], 0)
        self.assertEqual(result.iloc[0]["Shares"], MAX_SAFE_COUNT)
        self.assertEqual(len(result.iloc[0]["Text"]), 25_000)

    def test_platform_summaries_aggregate_and_bound_counts(self):
        normalized = normalize_social_data(
            pd.DataFrame(
                {
                    "platform": ["A", "A", "B" * (MAX_PLATFORM_LENGTH + 1)],
                    "followers": [4, 6, MAX_SAFE_COUNT],
                    "likes": [1, 2, MAX_SAFE_COUNT],
                    "comments": [3, 4, 0],
                    "shares": [5, 6, 0],
                }
            )
        )
        summary = summarize_platforms(normalized)

        self.assertEqual(summary.loc[0, "Followers"], 10)
        self.assertEqual(summary.loc[0, "Likes"], 3)
        self.assertEqual(summary.loc[0, "Comments"], 7)
        self.assertEqual(summary.loc[0, "Shares"], 11)
        self.assertEqual(len(summary.loc[1, "Platform"]), MAX_PLATFORM_LENGTH)
        self.assertEqual(metric_total(normalized, "Followers"), MAX_SAFE_COUNT)

    def test_csv_reader_enforces_size_row_and_encoding_bounds(self):
        valid = read_social_csv(BytesIO(b"platform,likes\nX,1\n"), max_bytes=30)
        self.assertEqual(valid.loc[0, "likes"], 1)

        with self.assertRaisesRegex(SocialDataError, "too large"):
            read_social_csv(BytesIO(b"platform,likes\nX,1\n"), max_bytes=10)
        with self.assertRaisesRegex(SocialDataError, "too many rows"):
            read_social_csv(
                BytesIO(b"platform,likes\nX,1\nY,2\n"),
                max_rows=1,
            )
        with self.assertRaisesRegex(SocialDataError, "valid UTF-8"):
            read_social_csv(BytesIO(b"\xff\xfe"))

    def test_top_platform_handles_empty_filters_and_selects_the_maximum(self):
        empty = pd.DataFrame(columns=["Platform", "Followers"])
        populated = pd.DataFrame({"Platform": ["One", "Two"], "Followers": [10, 20]})

        self.assertIsNone(top_platform(empty))
        self.assertEqual(top_platform(populated)["Platform"], "Two")


if __name__ == "__main__":
    unittest.main()
