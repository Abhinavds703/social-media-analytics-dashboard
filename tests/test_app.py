import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).parents[1] / "app.py"
XQUIK_CSV = (
    b"resultType,source,text,authorFollowers,likeCount,replyCount,"
    b"retweetCount,quoteCount\n"
    b"tweet,Twitter Web App,Launch,100,12,3,4,2\n"
)


class DashboardTests(unittest.TestCase):
    def test_default_data_and_empty_filter_render_without_exceptions(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=20)

        self.assertEqual(len(app.exception), 0)
        self.assertEqual(
            [(metric.label, metric.value) for metric in app.metric],
            [
                ("Followers", "65000"),
                ("Likes", "22100"),
                ("Comments", "1590"),
                ("Shares", "780"),
            ],
        )

        app.multiselect[0].set_value([]).run(timeout=20)

        self.assertEqual(len(app.exception), 0)
        self.assertEqual([metric.value for metric in app.metric], ["0"] * 4)
        self.assertEqual(
            [message.value for message in app.info],
            ["Select at least one platform to display charts and rankings."],
        )

    def test_xquik_upload_renders_camel_case_metrics(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=20)
        app.file_uploader[0].upload(
            "xquik.csv",
            XQUIK_CSV,
            "text/csv",
        ).run(timeout=20)

        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.multiselect[0].options, ["X (Twitter)"])
        self.assertEqual(
            [metric.value for metric in app.metric],
            ["100", "12", "3", "6"],
        )
        self.assertEqual(
            [message.value for message in app.info],
            ["X (Twitter) - 100 Followers"],
        )

    def test_invalid_upload_shows_an_actionable_error(self):
        app = AppTest.from_file(str(APP_PATH)).run(timeout=20)
        app.file_uploader[0].upload(
            "broken.csv",
            b"\xff\xfe",
            "text/csv",
        ).run(timeout=20)

        self.assertEqual(len(app.exception), 0)
        self.assertEqual(
            [message.value for message in app.error],
            ["CSV could not be read. Upload a valid UTF-8 CSV file."],
        )


if __name__ == "__main__":
    unittest.main()
