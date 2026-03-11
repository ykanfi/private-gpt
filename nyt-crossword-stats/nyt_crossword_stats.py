#!/usr/bin/env python3
"""Download NYT Crossword puzzle stats to CSV.

Usage:
    1. Log into nytimes.com/crosswords in your browser.
    2. Open DevTools → Application → Cookies and copy the value of NYT-S.
    3. Run:  python nyt_crossword_stats.py --cookie "YOUR_NYT-S_VALUE"

    Optionally specify a date range:
        python nyt_crossword_stats.py --cookie "..." --start 2024-01-01 --end 2024-12-31

    Output is written to nyt_crossword_stats.csv (override with --output).
"""

import argparse
import csv
import sys
import time
from datetime import date, datetime, timedelta

import requests

STATS_URL = "https://nyt-games-prd.appspot.com/svc/crosswords/v6/game/daily/{date_str}.json"
PUZZLE_LIST_URL = "https://nyt-games-prd.appspot.com/svc/crosswords/v3/{user_id}/puzzles.json"
USER_INFO_URL = "https://nyt-games-prd.appspot.com/svc/crosswords/v2/user.json"

DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def get_session(cookie: str) -> requests.Session:
    session = requests.Session()
    session.cookies.set("NYT-S", cookie, domain=".nytimes.com")
    session.headers.update(
        {"User-Agent": "Mozilla/5.0 (compatible; nyt-crossword-stats/1.0)"}
    )
    return session


def get_user_id(session: requests.Session) -> int:
    resp = session.get(USER_INFO_URL)
    resp.raise_for_status()
    return resp.json()["user"]["user_id"]


def fetch_puzzles(
    session: requests.Session,
    user_id: int,
    start: date,
    end: date,
) -> list[dict]:
    """Fetch the list of puzzles the user has interacted with."""
    params = {
        "publish_type": "daily",
        "sort_order": "asc",
        "sort_by": "print_date",
        "date_start": start.isoformat(),
        "date_end": end.isoformat(),
    }
    url = PUZZLE_LIST_URL.format(user_id=user_id)
    resp = session.get(url, params=params)
    resp.raise_for_status()
    return resp.json().get("results", [])


def fetch_game(session: requests.Session, date_str: str) -> dict | None:
    """Fetch detailed solve data for a single puzzle date."""
    url = STATS_URL.format(date_str=date_str)
    resp = session.get(url)
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    return resp.json()


def format_seconds(seconds: int | None) -> str:
    if seconds is None:
        return ""
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


def puzzle_to_row(puzzle: dict, game: dict | None) -> dict:
    print_date = puzzle.get("print_date", "")
    dt = datetime.strptime(print_date, "%Y-%m-%d") if print_date else None
    day_of_week = DAY_NAMES[dt.weekday()] if dt else ""

    solved = puzzle.get("solved", False)
    checked = False
    revealed = False
    solve_seconds = None
    opened = puzzle.get("opened", False)

    if game:
        calcs = game.get("calcs", {})
        solve_seconds = calcs.get("secondsSpentSolving")
        checked = calcs.get("checked", False)
        revealed = calcs.get("revealed", False)
        solved = calcs.get("solved", solved)

    return {
        "date": print_date,
        "day": day_of_week,
        "solved": solved,
        "time": format_seconds(solve_seconds),
        "seconds": solve_seconds if solve_seconds is not None else "",
        "opened": opened,
        "checked": checked,
        "revealed": revealed,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Download NYT Crossword stats to CSV."
    )
    parser.add_argument(
        "--cookie",
        required=True,
        help="Value of the NYT-S cookie from nytimes.com",
    )
    parser.add_argument(
        "--start",
        type=date.fromisoformat,
        default=date(2014, 1, 1),
        help="Start date (YYYY-MM-DD). Default: 2014-01-01",
    )
    parser.add_argument(
        "--end",
        type=date.fromisoformat,
        default=date.today(),
        help="End date (YYYY-MM-DD). Default: today",
    )
    parser.add_argument(
        "--output",
        default="nyt_crossword_stats.csv",
        help="Output CSV filename. Default: nyt_crossword_stats.csv",
    )
    args = parser.parse_args()

    session = get_session(args.cookie)

    print("Fetching user info...")
    try:
        user_id = get_user_id(session)
    except requests.HTTPError as e:
        print(f"Error: Could not authenticate. Is your NYT-S cookie valid?\n{e}", file=sys.stderr)
        sys.exit(1)

    print(f"Fetching puzzle list ({args.start} to {args.end})...")
    puzzles = fetch_puzzles(session, user_id, args.start, args.end)
    print(f"Found {len(puzzles)} puzzles.")

    if not puzzles:
        print("No puzzles found in the given date range.")
        sys.exit(0)

    fieldnames = ["date", "day", "solved", "time", "seconds", "opened", "checked", "revealed"]
    rows = []

    for i, puzzle in enumerate(puzzles):
        print_date = puzzle.get("print_date", "")
        game = fetch_game(session, print_date)
        row = puzzle_to_row(puzzle, game)
        rows.append(row)

        if (i + 1) % 50 == 0:
            print(f"  Fetched {i + 1}/{len(puzzles)}...")
        # Be polite to the API
        time.sleep(0.1)

    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    solved_count = sum(1 for r in rows if r["solved"])
    print(f"\nDone! Wrote {len(rows)} puzzles ({solved_count} solved) to {args.output}")


if __name__ == "__main__":
    main()
