"""Autopilot trigger: date-driven dental posts, no feed needed.

Contract (autopilot/watch.py): events(config, fixtures, today) -> list of
{"id", "title", "template", "fields", "data", "angle", "card"}.

Two kinds of events, both keyed by date so a run that repeats (or a cron that
fires every day) drafts each one once:

- Benefits countdown to the plan-year deadline (default Dec 31, for
  calendar-year plans). Default cadence (`schedule`): every 14 days from the
  day after "3 months before the deadline" (Oct 1 for Dec 31: Oct 1, 15, 29,
  Nov 12, 26), then every 7 days in the last month (Dec 1, 8, 15, 22, 29).
  Another deadline gets the same shape: Jun 30 gives Apr 1 ... then Jun 1, 8,
  15, 22, 29. A profile `countdown_offsets` (days before the deadline, e.g.
  "45, 30, 14, 7") replaces the cadence. Id: `benefits-<deadline>-d<offset>`,
  offset = days before the deadline. Only the most recent countdown date
  fires, and only within GRACE_DAYS of it, so a missed run never produces a
  stale "91 days left" post on day 85.
- Observances: National Children's Dental Health Month (Feb 1), National
  Dental Hygiene Month (Oct 1), back-to-school mouthguards (profile date,
  default Aug 1), Halloween (7 days before Oct 31). Id: `<kind>-<year>`.

The US public holiday list (lib/feeds/holidays.py, date.nager.at) only feeds
`open_days_left`: the office's open days from today to the deadline,
minus federal holidays and the closures in the profile.

CLI, for the skill (same numbers as the autopilot):

    python3 autopilot/trigger.py --today 2026-12-01 --memory ./dental-memory \
        [--holidays tests/fixtures/feeds/holidays-2026-us.json] [--all-offsets]
"""
from __future__ import annotations

import argparse
import calendar
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.feeds import holidays  # noqa: E402

GRACE_DAYS = 3
BIWEEKLY_DAYS = 14   # from 3 months before the deadline until its last month
WEEKLY_DAYS = 7      # in the last month before the deadline
WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September",
          "October", "November", "December"]


def _label(d: dt.date) -> str:
    return f"{d.strftime('%b')} {d.day}"


def _list(value, default):
    if value in (None, "", []):
        return list(default)
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value if str(v).strip()]
    return [v.strip() for v in str(value).split(",") if v.strip()]


def _mmdd(value, year: int, default: str) -> dt.date:
    text = str(value or default).strip()
    try:
        month, day = (int(x) for x in text.split("-")[-2:])
        return dt.date(year, month, day)
    except ValueError:
        month, day = (int(x) for x in default.split("-"))
        return dt.date(year, month, day)


def _open_weekdays(profile: dict) -> set[int]:
    days = _list(profile.get("open_days"), ["Mon", "Tue", "Wed", "Thu", "Fri"])
    out = {WEEKDAYS.index(d[:3].lower()) for d in days if d[:3].lower() in WEEKDAYS}
    return out or {0, 1, 2, 3, 4}


def _holiday_dates(fixtures: Path | None, years: set[int], holidays_file: Path | None) -> tuple[set, list]:
    """Federal (global) US holidays for the years needed. A missing feed is
    not fatal here: the countdown still works, open days just ignore holidays,
    and the event says so."""
    rows, notes = [], []
    if holidays_file:
        rows = holidays.parse(Path(holidays_file).read_bytes())
    elif fixtures:
        path = Path(fixtures) / holidays.FIXTURE
        rows = holidays.parse(path.read_bytes()) if path.is_file() else []
    else:
        for y in sorted(years):
            try:
                rows += holidays.parse(holidays.fetch(y))
            except Exception as exc:  # noqa: BLE001
                notes.append(f"holiday list {y} unavailable ({exc}); open days ignore holidays")
    return {r["date"] for r in rows if r.get("global")}, notes


def _count_open_days(start: dt.date, end: dt.date, weekdays: set[int], closed: set[str]) -> int:
    n, d = 0, start
    while d <= end:
        if d.weekday() in weekdays and d.isoformat() not in closed:
            n += 1
        d += dt.timedelta(days=1)
    return n


def _deadline(profile: dict, today: dt.date) -> dt.date:
    """The next plan-year deadline on or after today."""
    d = _mmdd(profile.get("benefits_deadline"), today.year, "12-31")
    return d if d >= today else _mmdd(profile.get("benefits_deadline"), today.year + 1, "12-31")


def _months_before(d: dt.date, months: int) -> dt.date:
    """Same day `months` earlier; a month-end deadline maps to a month end
    (Dec 31 -> Sep 30, Jun 30 -> Mar 31); a day the month lacks is clamped."""
    y, m = divmod(d.year * 12 + d.month - 1 - months, 12)
    m += 1
    last = calendar.monthrange(y, m)[1]
    month_end = d.day == calendar.monthrange(d.year, d.month)[1]
    return dt.date(y, m, last if month_end else min(d.day, last))


def schedule(deadline: dt.date) -> list[dt.date]:
    """Default countdown dates: every 14 days from the day after "3 months
    before" the deadline, then every 7 days from the day after "1 month
    before" (the last month) up to the deadline. For Dec 31: Oct 1, 15, 29,
    Nov 12, 26, Dec 1, 8, 15, 22, 29."""
    start = _months_before(deadline, 3) + dt.timedelta(days=1)
    last_month = _months_before(deadline, 1) + dt.timedelta(days=1)
    dates, d = [], start
    while d < last_month:
        dates.append(d)
        d += dt.timedelta(days=BIWEEKLY_DAYS)
    d = last_month
    while d <= deadline:
        dates.append(d)
        d += dt.timedelta(days=WEEKLY_DAYS)
    return dates


def offsets_for(profile: dict, deadline: dt.date) -> list[int]:
    """Days before the deadline to post, largest first: the profile's
    countdown_offsets when set, else the default cadence (`schedule`)."""
    custom = {int(x) for x in _list(profile.get("countdown_offsets"), [])
              if str(x).isdigit() and 0 < int(x) <= 120}
    if custom:
        return sorted(custom, reverse=True)
    return [(deadline - d).days for d in schedule(deadline)]


def countdown(profile: dict, today: dt.date, fixtures: Path | None = None, holidays_file: Path | None = None,
              all_offsets: bool = False) -> list[dict]:
    deadline = _deadline(profile, today)
    offsets = offsets_for(profile, deadline)
    days_left = (deadline - today).days
    crossed = [o for o in offsets if deadline - dt.timedelta(days=o) <= today]
    if not crossed:
        return []
    offset = min(crossed)  # the most recent countdown date
    fired_on = deadline - dt.timedelta(days=offset)
    if not all_offsets and (today - fired_on).days > GRACE_DAYS:
        return []
    # next year's list too: New Year's Day on a Saturday is observed on Friday Dec 31 (2027 -> 2028)
    fed, notes = _holiday_dates(fixtures, {today.year, deadline.year, deadline.year + 1}, holidays_file)
    closed = fed | set(_list(profile.get("closed_dates"), []))
    open_left = _count_open_days(today, deadline, _open_weekdays(profile), closed)
    calendar_year = deadline.month == 12 and deadline.day == 31
    data = {
        "deadline": deadline.isoformat(), "deadline_label": _label(deadline),
        "plan_year": str(deadline.year),
        "next_plan_year": str(deadline.year + 1) if calendar_year else "the next plan year",
        "days_left": str(days_left), "open_days_left": str(open_left), "offset": str(offset),
        "today": today.isoformat(), "calendar_year_plan": "yes" if calendar_year else "no",
        "holidays_counted": "no" if notes else "yes",
    }
    plan_words = ("If your dental plan runs on the calendar year" if calendar_year
                  else f"If your dental plan year ends on {_label(deadline)}")
    rollover_words = f"into {deadline.year + 1}" if calendar_year else "into the next plan year"
    open_days_sentence = (f"Our office is open {open_left} more day{'s' if open_left != 1 else ''} before "
                          f"{_label(deadline)}. " if open_left > 0 else "")
    deadline_subject = _label(deadline) if calendar_year else "that"
    fields = {**data, "plan_words": plan_words, "rollover_words": rollover_words,
              "open_days_sentence": open_days_sentence,
              "deadline_subject": deadline_subject}
    return [{
        "id": f"benefits-{deadline.isoformat()}-d{offset}",
        "title": f"Benefits countdown: {days_left} days to {_label(deadline)}",
        "template": "benefits_countdown",
        "fields": fields,
        "data": data,
        "notes": notes,
        "angle": (f"{plan_words}, its yearly benefits end on {_label(deadline)}, {days_left} days from today, "
                  "and on most plans unused benefits do not roll over (ADA MouthHealthy). Invite people to book "
                  "and to check what their plan still covers. Never say all plans reset, never name a dollar "
                  "maximum, never name or hint at a patient."),
        "card": {"kind": "stat", "value": f"{days_left} days",
                 "label": f"until {_label(deadline)}, when calendar-year dental plans start over" if calendar_year
                 else f"until {_label(deadline)}, the end of your plan year",
                 "source": "check your own plan document"},
    }]


def _observances(profile: dict, today: dt.date) -> list[dict]:
    y = today.year
    school = _mmdd(profile.get("back_to_school"), y, "08-01")
    out = [
        ("ncdhm", dt.date(y, 2, 1), "observance_ncdhm", "National Children's Dental Health Month",
         "February is National Children's Dental Health Month (an American Dental Association observance). "
         "Parents: habits that protect kids' teeth, and an invitation to book a child's checkup. No child's "
         "name or photo.",
         {"kind": "checklist", "title": "Kids' teeth this month",
          "items": ["Brush twice a day with fluoride toothpaste", "Clean between teeth once a day",
                    "Water between meals", "A checkup on the calendar"]}),
        ("ndhm", dt.date(y, 10, 1), "observance_ndhm", "National Dental Hygiene Month",
         "October is National Dental Hygiene Month (American Dental Hygienists' Association). Thank the "
         "practice's hygienists as a team (first names only if rules.md allows them).",
         {"kind": "post", "text": "October is National Dental Hygiene Month. Thank you to our hygienists."}),
        ("mouthguards", school, "mouthguards", "Back to school: sports mouthguards",
         "Fall sports start with school: a mouthguard protects teeth in contact sports. Practical, no fear, "
         "no injury statistics unless sourced.",
         {"kind": "checklist", "title": "Mouthguard check",
          "items": ["Fits snugly, does not fall out", "Lets your child talk and breathe",
                    "Rinsed and kept in a vented case", "Replaced when worn or outgrown"]}),
        ("halloween", dt.date(y, 10, 31) - dt.timedelta(days=7), "halloween", "Halloween candy and teeth",
         "Halloween is a week away: candy timing (with meals, not all day), water after, brushing before bed. "
         "Friendly, no shaming.",
         {"kind": "checklist", "title": "Halloween and teeth",
          "items": ["Candy with a meal, not all day", "Water after sweets", "Brush before bed",
                    "Sticky candy stays on teeth longer"]}),
    ]
    events = []
    for key, start, template, title, angle, card in out:
        if start <= today <= start + dt.timedelta(days=GRACE_DAYS):
            data = {"year": str(y), "date": start.isoformat(), "date_label": _label(start),
                    "month_name": MONTHS[start.month - 1]}
            events.append({"id": f"{key}-{y}", "title": f"{title} {y}", "template": template,
                           "fields": dict(data), "data": data, "angle": angle, "card": card})
    return events


def events(config: dict, fixtures: Path | None = None, today: str = "") -> list[dict]:
    profile = dict(config.get("profile") or {})
    for key in ("countdown_offsets", "benefits_deadline", "open_days", "closed_dates", "back_to_school"):
        if key in config and key not in profile:
            profile[key] = config[key]
    today_d = dt.date.fromisoformat(today) if today else dt.date.today()
    return countdown(profile, today_d, fixtures) + _observances(profile, today_d)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--today", default="", help="YYYY-MM-DD (default: the system date)")
    ap.add_argument("--memory", type=Path, help="business memory folder (profile.md)")
    ap.add_argument("--config", type=Path, help="autopilot config JSON instead of --memory")
    ap.add_argument("--holidays", type=Path, help="saved date.nager.at JSON instead of fetching")
    ap.add_argument("--all-offsets", action="store_true",
                    help="countdown numbers for --today even off a countdown date (manual post)")
    args = ap.parse_args()
    profile = {}
    if args.config:
        cfg = json.loads(args.config.read_text(encoding="utf-8"))
        profile = {**cfg, **(cfg.get("profile") or {})}
    if args.memory:
        from lib import memory
        profile.update(memory.load_profile(args.memory))
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    out = countdown(profile, today, holidays_file=args.holidays, all_offsets=args.all_offsets)
    if args.all_offsets and not out:
        # before the first offset: still give the numbers, flagged as off-schedule
        prof = {**profile, "countdown_offsets": str((_deadline(profile, today) - today).days)}
        out = countdown(prof, today, holidays_file=args.holidays, all_offsets=True)
    out += _observances(profile, today)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
