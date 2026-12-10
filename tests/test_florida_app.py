import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from florida_upload import TEMPLATE


class FloridaAppTests(unittest.TestCase):
    def test_streamlit_upload_is_the_only_slate_source(self):
        path = Path(__file__).resolve().parents[1] / "ncaaf_plus_2026.py"
        match = dict(away="Iowa Hawkeyes", away_short="Iowa",
                     home="Tennessee Volunteers", home_short="Tennessee",
                     div="FBS", kickoff="2026-12-19T17:05:00+00:00",
                     away_score="21", home_score="14", status="STATUS_FINAL")
        extra = dict(match, away="Oregon Ducks", away_short="Oregon",
                     home="Duke Blue Devils", home_short="Duke")
        with patch("weekly_schedule.load_dates", return_value=(
            [match, extra], [], "mock ESPN", "Some daily schedule requests failed."
        )) as scores:
            app = AppTest.from_file(str(path)).run()
            self.assertFalse(app.exception)
            self.assertTrue(any("No Florida board uploaded" in msg.value for msg in app.info))
            scores.assert_not_called()
            if not hasattr(app, "file_uploader"):
                self.skipTest("Installed Streamlit AppTest cannot simulate CSV uploads")

            def upload(name, rows):
                app.file_uploader[0].set_value((name + ".csv", (TEMPLATE + rows).encode(), "text/csv")).run()
                self.assertFalse(app.exception)
                return [msg.value for msg in app.markdown if "class='game-card'" in msg.value]

            cards = upload("good", "Iowa,Tennessee,2026-12-19 12:00,FBS\n"
                                  "Indiana,BYU,2026-12-18 20:00,FBS\n")
            self.assertEqual(len(cards), 2)
            self.assertIn("Indiana", cards[0])
            self.assertIn("FINAL: Iowa 21–14 Tennessee", cards[1])
            self.assertNotIn("Oregon Ducks", "".join(cards))
            self.assertTrue(any("ESPN scores may be unavailable" in msg.value for msg in app.caption))

            self.assertEqual(upload("bad", "Indiana,BYU,not-a-date,FBS\n"), [])
            self.assertTrue(any("Florida board not loaded" in msg.value for msg in app.error))
            self.assertEqual(upload("empty", ""), [])
            self.assertTrue(any("no matchups" in msg.value for msg in app.info))
