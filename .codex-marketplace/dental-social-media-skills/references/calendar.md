# Year calendar for dental practice posts

Dated hooks for planning. Dates fixed by a publisher or by law are marked
with their source; the rest are seasonal habits. Check each year's
materials before posting.

Contents
- Every week
- By month
- The benefits countdown
- Yearly and movable dates

## Every week

- **Monday or Tuesday:** an education post (habit, myth, what a checkup
  includes).
- **Midweek:** team or office post (with the person's yes).
- **Friday:** a light post (a tip card, a community note); holiday hours
  before long weekends.

## By month

| Month | Hooks |
|---|---|
| January | New plan year for calendar-year plans (say "if your plan runs on the calendar year"); New Year habits; Jan 1 office hours |
| February | National Children's Dental Health Month (ADA); Valentine's candy and teeth; Presidents Day hours |
| March | Spring break appointments for kids; tooth-friendly snacks |
| April | Spring sports start: mouthguards for spring sports |
| May | Graduation and wedding season: plan ahead for whitening questions (no promised results); Memorial Day hours |
| June | Summer schedule; travel tips for teeth (a travel kit checklist) |
| July | July 4 hours (July 4, 2027 is a Sunday: the federal holiday is observed Monday, July 5; take the date from the holiday feed); summer drinks and teeth (sugar, acid, water) |
| August | Back to school: checkups before the school year, sports mouthguards (profile date) |
| September | Labor Day hours; fall sports; "if your plan runs on the calendar year, there are four months left" (no countdown number yet) |
| October | Countdown starts Oct 1, then every 2 weeks (Oct 1, 15, 29); National Dental Hygiene Month (ADHA): thank your hygienists; Halloween a week before Oct 31 |
| November | Countdown every 2 weeks (Nov 12, 26); Thanksgiving hours; "have you used this year's checkups?" |
| December | Countdown every week (Dec 1, 8, 15, 22, 29); holiday closures (federal holidays from the holiday feed plus `closed_dates`); New Year's Eve hours |

## The benefits countdown

Default cadence: **every 2 weeks from October 1 through November, then every
week in December**, up to the deadline. For calendar-year plans (deadline
Dec 31), 2026:

| Offset | Date in 2026 | Weekday | Phase |
|---|---|---|---|
| d91 | Oct 1 | Thursday | every 2 weeks |
| d77 | Oct 15 | Thursday | every 2 weeks |
| d63 | Oct 29 | Thursday | every 2 weeks |
| d49 | Nov 12 | Thursday | every 2 weeks |
| d35 | Nov 26 | Thursday (Thanksgiving: a draft, post it when you like) | every 2 weeks |
| d30 | Dec 1 | Tuesday | weekly |
| d23 | Dec 8 | Tuesday | weekly |
| d16 | Dec 15 | Tuesday | weekly |
| d9 | Dec 22 | Tuesday | weekly |
| d2 | Dec 29 | Tuesday | weekly |

Another plan year gets the same shape relative to its deadline: every 14
days from the day after "3 months before the deadline", then every 7 days
from the day after "1 month before" (the last month) up to the deadline. A
month-end deadline maps to month ends, so `06-30` (a July 1 plan year) gives
Apr 1, 15, 29, May 13, 27, then Jun 1, 8, 15, 22, 29; `09-15` gives Jun 16,
30, Jul 14, 28, Aug 11, then Aug 16, 23, 30, Sep 6, 13. Code:
`schedule()` in `autopilot/trigger.py`.

To post on other days instead, set `countdown_offsets` in the profile (days
before the deadline, e.g. `45, 30, 14, 7`): it replaces the cadence. Set
`benefits_deadline` (MM-DD) for a plan year that does not end Dec 31. The posts always say "if your plan runs on the calendar
year" (or "if your plan year ends on <date>") and add the "Plans differ"
line; the days left and open days left come from `autopilot/trigger.py`.

## Yearly and movable dates

- Federal holidays (from `https://date.nager.at/api/v3/PublicHolidays/<year>/US`;
  saved list for 2026 in `tests/fixtures/feeds/holidays-2026-us.json`):
  hours and closure posts the week before. Weekend holidays move: in
  2027 Christmas is observed Friday, Dec 24, and New Year's Day 2028 is
  observed Friday, Dec 31, 2027 (date.nager.at lists that one under 2028;
  checked 2026-12-04; the autopilot reads next year's list too, so it is
  counted as a holiday).
- National Children's Dental Health Month: all of February (ADA page:
  2026 materials continue from 2025, new designs for 2027).
- National Dental Hygiene Month: all of October (ADHA, 2026 page live).
- School start: your district's calendar (`back_to_school` in the profile).
- Daylight saving time ends early November: "the evening routine" post.
- Local: school health fairs, community events, your practice anniversary
  (`facts.md`).
