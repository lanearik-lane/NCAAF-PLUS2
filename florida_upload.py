"""Parse a user-transcribed Hard Rock Bet Florida board without adding fixtures."""
import csv
import datetime as dt
import io
import re

from florida_board import ET, norm

COLUMNS = ("away", "home", "kickoff_et", "division")
TEMPLATE = ",".join(COLUMNS) + "\n"
DIVISIONS = {"FBS", "FCS", "D-II", "D-III"}
UTC = dt.timezone.utc


def _kickoff(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}", value):
        raise ValueError("kickoff_et must use YYYY-MM-DD HH:MM (24-hour Eastern time)")
    try:
        local = dt.datetime.strptime(value, "%Y-%m-%d %H:%M")
    except ValueError:
        raise ValueError("kickoff_et is not a valid date and time") from None
    first, second = (local.replace(tzinfo=ET, fold=fold) for fold in (0, 1))
    if first.utcoffset() != second.utcoffset():
        raise ValueError("kickoff_et falls in an ambiguous or skipped Eastern daylight-saving hour")
    return first


def parse_upload(raw):
    if len(raw) > 256 * 1024:
        raise ValueError("CSV must be at most 256 KB")
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(COLUMNS) or set(headers) != set(COLUMNS):
            raise ValueError("CSV headers must be away, home, kickoff_et, division")
        games, seen, dates = [], set(), set()
        for row in reader:
            try:
                if None in row or any(row[column] is None for column in COLUMNS):
                    raise ValueError("Expected four CSV fields")
                away, home, kickoff_et, division = (row[column].strip() for column in COLUMNS)
                for team in (away, home):
                    if (not 1 <= len(team) <= 80 or not norm(team)
                        or any(not (ch.isalnum() or ch in " .&'’()-") for ch in team)):
                        raise ValueError("Enter valid school names without markup")
                if norm(away) == norm(home):
                    raise ValueError("Away and home must be different schools")
                kickoff = _kickoff(kickoff_et)
                if division not in DIVISIONS:
                    raise ValueError("Division must be FBS, FCS, D-II, or D-III")
                key = (frozenset((norm(away), norm(home))), kickoff.date())
                if key in seen:
                    raise ValueError("Duplicate matchup on the same Eastern date")
                seen.add(key)
                dates.add(kickoff.date())
                if len(games) >= 250 or len(dates) > 14:
                    raise ValueError("Use at most 250 games across 14 distinct kickoff dates")
                games.append(dict(away=away, home=home, div=division,
                                  kickoff=kickoff.astimezone(UTC).isoformat(),
                                  time=kickoff.strftime("%I:%M %p").lstrip("0"),
                                  tv="", conf="", venue="", neutral=False,
                                  away_rank="", home_rank="", away_rec="", home_rec="",
                                  away_score="", home_score="", status="scheduled"))
            except ValueError as exc:
                raise ValueError(f"Line {reader.line_num}: {exc}") from None
        return sorted(games, key=lambda game: game["kickoff"])
    except (UnicodeDecodeError, csv.Error):
        raise ValueError("Save the board as a valid UTF-8 CSV") from None


def board_dates(games):
    return tuple(sorted({dt.datetime.fromisoformat(g["kickoff"]).astimezone(ET).date()
                         for g in games}))


def enrich_scores(games, fixtures):
    """Only overlay unambiguous ESPN matches; never append or rename board rows."""
    result = []
    for game in games:
        kickoff = dt.datetime.fromisoformat(game["kickoff"])
        candidates = []
        for fixture in fixtures:
            if fixture["div"] != game["div"]:
                continue
            other_kickoff = dt.datetime.fromisoformat(fixture["kickoff"])
            if other_kickoff.astimezone(ET).date() != kickoff.astimezone(ET).date():
                continue
            if all(norm(game[side]) in {norm(fixture[side]), norm(fixture.get(side + "_short", ""))}
                   for side in ("away", "home")):
                candidates.append(fixture)
        enriched = dict(game)
        if len(candidates) == 1:
            for field in ("tv", "neutral", "status", "away_rank", "home_rank",
                          "away_rec", "home_rec", "away_score", "home_score"):
                if field in candidates[0]:
                    enriched[field] = candidates[0][field]
            # The legacy app puts the venue into an HTML card. Do not propagate markup.
            venue = candidates[0].get("venue", "")
            if "<" not in venue and ">" not in venue:
                enriched["venue"] = venue
        result.append(enriched)
    return result
