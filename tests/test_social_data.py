import unittest

import pandas as pd

from social_data import normalize_social_data, top_platform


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

    def test_top_platform_handles_empty_filters_and_selects_the_maximum(self):
        empty = pd.DataFrame(columns=["Platform", "Followers"])
        populated = pd.DataFrame({"Platform": ["One", "Two"], "Followers": [10, 20]})

        self.assertIsNone(top_platform(empty))
        self.assertEqual(top_platform(populated)["Platform"], "Two")


if __name__ == "__main__":
    unittest.main()
