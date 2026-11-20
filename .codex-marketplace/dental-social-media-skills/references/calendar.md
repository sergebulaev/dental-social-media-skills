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
| July | July 4 hours; summer drinks and teeth (sugar, acid, water) |
| August | Back to school: checkups before the school year, sports mouthguards (profile date) |
| September | Labor Day hours; fall sports; "if your plan runs on the calendar year, there are four months left" (no countdown number yet) |
| October | National Dental Hygiene Month (ADHA): thank your hygienists; Halloween a week before Oct 31 |
| November | Countdown d45 before Dec 31 (around Nov 16); Thanksgiving hours; "have you used this year's checkups?" |
| December | Countdown d30, d14, d7; holiday closures (federal holidays from the holiday feed plus `closed_dates`); New Year's Eve hours |

## The benefits countdown

For calendar-year plans (deadline Dec 31) with the default offsets:

| Offset | Date in 2026 | Weekday |
|---|---|---|
| d45 | Nov 16 | Monday |
| d30 | Dec 1 | Tuesday |
| d14 | Dec 17 | Thursday |
| d7 | Dec 24 | Thursday |

Change `countdown_offsets` and `benefits_deadline` in the profile; a
practice whose patients mostly have a July 1 plan year sets `06-30` and gets
a summer countdown. The posts always say "if your plan runs on the calendar
year" (or "if your plan year ends on <date>") and add the "Plans differ"
line; the days left and open days left come from `autopilot/trigger.py`.

## Yearly and movable dates

- Federal holidays (from `https://date.nager.at/api/v3/PublicHolidays/<year>/US`;
  saved list for 2026 in `tests/fixtures/feeds/holidays-2026-us.json`):
  hours and closure posts the week before.
- National Children's Dental Health Month: all of February (ADA page:
  2026 materials continue from 2025, new designs for 2027).
- National Dental Hygiene Month: all of October (ADHA, 2026 page live).
- School start: your district's calendar (`back_to_school` in the profile).
- Daylight saving time ends early November: "the evening routine" post.
- Local: school health fairs, community events, your practice anniversary
  (`facts.md`).
