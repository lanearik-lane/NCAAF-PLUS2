import datetime as dt
import unittest

from florida_upload import TEMPLATE, board_dates, enrich_scores, parse_upload
from weekly_schedule import load_dates

A = "Iowa,Tennessee,2026-12-19 12:00,FBS"
B = "Indiana,BYU,2026-12-18 20:00,FBS"
C = "Miami,Florida,2026-09-19 15:30,FBS"


def upload(*lines):
    return parse_upload((TEMPLATE + "\n".join(lines)).encode())


class FloridaUploadTests(unittest.TestCase):
    def test_only_uploaded_games_sorted_across_calendar_weeks(self):
        games = upload(A, C, B)
        self.assertEqual([g["away"] for g in games], ["Miami", "Indiana", "Iowa"])
        self.assertEqual(games[0]["kickoff"], "2026-09-19T19:30:00+00:00")
        self.assertEqual(games[1]["kickoff"], "2026-12-19T01:00:00+00:00")
        self.assertEqual(board_dates(games), tuple(map(dt.date.fromisoformat,
                         ("2026-09-19", "2026-12-18", "2026-12-19"))))

    def test_empty_header_and_utf8_bom(self):
        self.assertEqual(upload(), [])
        self.assertEqual(len(parse_upload(("\ufeff" + TEMPLATE + A).encode())), 1)

    def test_bad_input_rejects_whole_file(self):
        for line in ("Iowa,Tennessee,2026-12-19,FBS", "Iowa,Tennessee,2026-12-19 12:00",
                     "Iowa,Tennessee,2026-12-19 12:00,NFL",
                     "Iowa,Iowa,2026-12-19 12:00,FBS",
                     "Iowa,<img onerror=x>,2026-12-19 12:00,FBS",
                     "Iowa,Tennessee,2026-03-08 02:30,FBS",
                     "Iowa,Tennessee,2026-11-01 01:30,FBS",
                     "Iowa,Tennessee,2026-02-30 12:00,FBS",
                     "Tennessee,Iowa,2026-12-19 12:05,FBS"):
            with self.subTest(line=line), self.assertRaisesRegex(ValueError, "Line 3"):
                upload(A, line)

    def test_es_score_matching_never_changes_slate_or_board_kickoff(self):
        games = upload(A, B)
        match = dict(games[1], away="Iowa Hawkeyes", away_short="Iowa",
                     home="Tennessee Volunteers", home_short="Tennessee",
                     kickoff="2026-12-19T17:05:00+00:00", status="STATUS_FINAL",
                     away_score="21", home_score="14")
        not_on_board = dict(match, away="Oregon Ducks", away_short="Oregon")
        wrong_day = dict(match, kickoff="2026-12-20T17:00:00+00:00", away_score="99")
        result = enrich_scores(games, [not_on_board, wrong_day, match])
        self.assertEqual(result[0], games[0])
        self.assertEqual(result[1]["away_score"], "21")
        self.assertEqual(result[1]["away"], "Iowa")
        self.assertEqual(result[1]["kickoff"], games[1]["kickoff"])

    def test_no_espn_match_or_ambiguous_match_keeps_board_row(self):
        games = upload(A)
        self.assertEqual(enrich_scores(games, []), games)
        self.assertEqual(enrich_scores(games, [dict(games[0]), dict(games[0])]), games)

    def test_espn_uses_exact_requested_dates_even_in_playoffs(self):
        calls = []
        class Response:
            def raise_for_status(self):
                pass
            def json(self):
                return {"events": []}
        def get(_url, params, **_kwargs):
            calls.append(params)
            return Response()
        dates = (dt.date(2026, 12, 18), dt.date(2026, 12, 19))
        load_dates(dates, get)
        self.assertEqual({p["dates"] for p in calls}, {"20261218", "20261219"})
        self.assertEqual(len(calls), 8)


if __name__ == "__main__":
    unittest.main()
