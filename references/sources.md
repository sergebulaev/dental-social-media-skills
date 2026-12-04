# Sources of dental post ideas

Where posts come from, how often, in what format, and what to do when a
site refuses a script. Checked 2026-11-19 from a US server; every URL and
status below re-checked 2026-12-04 (same results unless noted).

Contents
- The benefits calendar (date-driven, automatic)
- US public holidays (yearly, automatic)
- Dental observances (yearly)
- MyHealthfinder oral health topics (as updated)
- ADA MouthHealthy (evergreen)
- FDA device recalls (rare)
- Your own sources
- Manual fallback for any source

## The benefits calendar (date-driven, automatic)

- **What:** the countdown to the end of the plan year. Many plans run on the
  calendar year (deadline Dec 31) and on most plans unused benefits do not
  roll over (ADA MouthHealthy, below); some plans use another plan year.
- **Source:** no feed. The deadline (`benefits_deadline`, MM-DD, default
  12-31), the countdown days (default cadence: every 2 weeks from Oct 1, weekly in
  December, shifted for another deadline: `calendar.md`; `countdown_offsets`
  in the profile replaces it),
  `open_days` and `closed_dates` come from `profile.md` (or the autopilot
  config). Arithmetic in `autopilot/trigger.py` (`countdown`): `days_left`,
  `open_days_left`, `deadline_label`, `next_plan_year`.
- **Cadence:** each countdown date fires once (dedup id
  `benefits-<deadline>-d<offset>`); a run up to 3 days late still fires,
  later than that it waits for the next countdown date.
- **Used by:** `dental-benefits-countdown` (`python3 autopilot/trigger.py
  --today <date> --memory <memory> --all-offsets`) and the autopilot (daily
  13:15 UTC).
- **Say it right:** "If your dental plan runs on the calendar year, Dec 31
  is the last day to use this year's dental benefits." Never "your
  benefits expire Dec 31" to everyone; never a dollar maximum.

## US public holidays (yearly, automatic)

- **URL:** `https://date.nager.at/api/v3/PublicHolidays/<year>/US` (JSON,
  free, no key; HTTP 200 on 2026-11-19 for 2026 and 2027).
- **Parser:** `lib/feeds/holidays.py` (`parse`): date, name, `global` (true
  for federal holidays; state holidays carry `counties`).
- **Used for:** `open_days_left` in the countdown (federal holidays are
  subtracted on top of `closed_dates`), holiday-hours posts. Saved copy:
  `tests/fixtures/feeds/holidays-2026-us.json`.
- If the fetch fails, the countdown still runs and says open days ignore
  holidays (`holidays_counted: no`).

## Dental observances (yearly)

| Observance | When | Source (HTTP on 2026-11-19) |
|---|---|---|
| National Children's Dental Health Month | February | ADA, `https://www.ada.org/resources/community-initiatives/national-childrens-dental-health-month` (200). The page says the 2026 materials continue from 2025, new designs planned for 2027 |
| National Dental Hygiene Month | October | ADHA, `https://www.adha.org/ndhm` (200; on 2026-12-04 it redirects to `https://www.adha.org/national-dental-hygiene-month-2026/`, title "National Dental Hygiene Month 2026 - ADHA") |
| Back to school: sports mouthguards | the profile's `back_to_school` date | your school district calendar; mouthguard advice from ADA MouthHealthy |
| Halloween | October 31 (post a week before) | fixed date |

The trigger emits these on their dates (`ncdhm-<year>`, `ndhm-<year>`,
`mouthguards-<year>`, `halloween-<year>`). Other national health
observances: the ODPHP observance list moved (the old
`odphp.health.gov/national-health-observances` path returned 404 on
2026-11-19); check health.gov by hand before using one.

## MyHealthfinder oral health topics (as updated)

- **What:** plain-language consumer health topics from the U.S. Office of
  Disease Prevention and Health Promotion (ODPHP).
- **URL:** `https://odphp.health.gov/myhealthfinder/api/v4/topicsearch.json?keyword=teeth&lang=en`
  (JSON, free, no key; HTTP 200 on 2026-11-19, also with the bundle's
  user agent).
- **Format:** `Result.Resources.Resource[]` with `Id`, `Title`,
  `Categories`, `LastUpdate` (Unix time), `AccessibleVersion` (the page).
  On 2026-11-19 "teeth" returned 2 topics: "Take Care of Your Child's
  Teeth" (id 530) and "Oral Health for Older Adults: Quick Tips" (id 30591);
  "dental", "oral" and "gum" return mostly non-dental topics.
- **Parser:** `lib/feeds/myhealthfinder.py` (`fetch(keyword)`, `parse`,
  `check`): id, title, url, category, updated (ISO date). Saved copy:
  `tests/fixtures/feeds/myhealthfinder-teeth.json`.
- **Post:** "A plain-language guide from health.gov on your child's teeth"
  with the link, in the owner's words; quote no figure the page does not
  state. Good for February (children) and for older-adult audiences.

## ADA MouthHealthy (evergreen)

- `https://www.mouthhealthy.org/` (HTML, 200; A to Z topics at
  `/all-topics-a-z`). No RSS found; ADA News has no RSS at
  `adanews.ada.org/rss` (404). Manual: read the page, link it.
- The benefits page used by this bundle: "Use Dental Insurance Before the
  End of the Year", `https://www.mouthhealthy.org/dental-care/using-dental-benefits`
  (200, read 2026-11-19).

## FDA device recalls (rare)

- openFDA `https://api.fda.gov/device/enforcement.json?search=product_description:dental`
  (200) and the FDA recalls RSS
  `https://www.fda.gov/about-fda/contact-fda/stay-informed/rss-feeds/recalls/rss.xml`
  (200). Dental items are rare; a "you may have heard" post quotes the FDA
  item exactly and links it. Not wired into this bundle's autopilot.

## Your own sources

- Team: hygienists in October, birthdays and anniversaries with the
  person's yes, new hires.
- Technology and services you really offer (`facts.md`), each with the
  provider statement when it is a specialty-adjacent service.
- Community: school visits, health fairs, sponsorships (disclosed).
- Reviews: only with a `consent.md` HIPAA authorization, word for word.
- Questions people ask on the phone (no names): the best education posts.

## Manual fallback for any source

If a site refuses scripts or the feed changes shape:
1. Open the page in a browser.
2. Copy the row, date or paragraph you need and paste it into the chat, or
   save the file and give the path.
3. The skill quotes what you pasted exactly, with the date you say it was
   published. Nothing is filled in from memory. For the countdown, give the
   date and your open days; the arithmetic is shown.
