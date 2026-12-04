# Compliance for dental practice posts

What the writer and the Benefits Countdown check on every post and every
review reply, with the source, an example and the fix. Machine half:
`compliance-rules.json` (same ids), run by `scripts/check_post.py` and the
autopilot. Rules every vertical shares: `compliance-common.md`.

Verified 2026-11-19 against the sources named; citations re-read against
the primary sources on 2026-12-04; reviewed quarterly. **Not legal
advice.** "ADA" here means the American Dental Association and its
Principles of Ethics and Code of Professional Conduct (the edition "with
official advisory opinions revised to October 2025", read from ada.org on
2026-12-04, file `2026_code_of_ethics_complete.pdf`), not the Americans
with Disabilities Act. The ADA Code binds ADA
members; state dental boards have their own advertising rules, often
stricter, and HIPAA binds every covered entity.

Contents
- How to read a finding
- HIPAA: patients in posts (consent ledger)
- HIPAA: replies to reviews
- Before and after
- Claims: painless, guaranteed, permanent, best
- Specialist wording (ADA 5.H, 5.I)
- Health claims and fluoride (ADA 5.F.7, 2025)
- Influencers and fee splitting (ADA 4.E.1, 2025)
- Offers, prices and insurance
- The benefits deadline
- Children
- States
- Images
- What the check does not cover

## How to read a finding

| Level | Meaning | What the writer does |
|---|---|---|
| block | the post cannot go out as written | rewrites the passage, says what changed |
| fix | a required element is missing | adds it from the profile (provider statement) or the bundle (plan hedge); if the profile lacks it, asks, never invents |
| flag | a person must decide | keeps it, shows it, the owner decides (for a general dentist a "specialist" flag is always rewritten) |

## HIPAA: patients in posts (consent ledger)

A dental practice that bills insurance electronically is a HIPAA covered
entity. A patient's name, @handle, face, story, review or treatment is
protected health information, and using it in marketing needs a written
authorization: "a covered entity must obtain an authorization for any use or
disclosure of protected health information for marketing" (45 CFR
164.508(a)(3)(i), eCFR read 2026-12-04). A valid authorization has the core
elements of 164.508(c)(1): what is disclosed, by whom, to whom, the purpose,
an expiration date or event, and the signature and date; and the required
statements of 164.508(c)(2): the right to revoke in writing, whether
treatment can be conditioned on signing, and that the information may be
redisclosed. It may not be combined with another document (164.508(b)(3)),
so a line buried in an intake form does not meet it. The HIPAA Privacy Rule
final rule of November 19, 2026 (91 FR 74848, effective January 19, 2027)
does not amend 164.508 or 164.502(a) and (g); checked 2026-12-04.

| Id | Level | Rule | Fails | Passes |
|---|---|---|---|---|
| HIPAA-PATIENT-ID | block | No patient name, handle, spotlight or story without an authorization recorded in `consent.md` ("Thanks, Tom, for trusting us with your implants", "Sarah finished her braces today!", "Meet Jake, who just got his new crown", "the Garcia family") | "Painless implants guaranteed! Thanks @jane.doe for trusting us with your root canal" | "A question we hear a lot: does a root canal hurt? Here's what actually happens." |
| HIPAA-TESTIMONIAL | block | A patient's review or testimonial is reposted only with an authorization, quoted word for word | "A 5-star review from Kim: 'The team was so kind'" (no entry) | the same quote, with entry C-002 covering this network, ending "Shared with their written permission." |

The consent ledger (`consent.md` in memory): one entry per asset or person,
with `agreed` (HIPAA authorization signed, not a staff photo release),
`date`, `scope` (networks), `expires`. **No entry, an expired entry or a
network outside the scope: the post does not use it.** With a valid entry
the writer ends the post with "Shared with their written permission." (for a
child, "Shared with a parent's written permission."); the check looks for
that line, so it is never added without a valid entry: the writer looks the
entry up first (agreed, not expired, this network in scope), and
`scripts/check_post.py` also checks that a post carrying the line has a
matching `consent.md` entry for the platform.

OCR precedent outside dentistry: Complete P.T., Pool & Land Physical
Therapy (Los Angeles area) posted patient testimonials, with full names and
full-face photos, on its website without valid HIPAA authorizations; it paid
$25,000 and adopted a corrective action plan (HHS resolution agreement page,
February 2016, read 2026-12-04 from the Internet Archive copy of hhs.gov).

## HIPAA: replies to reviews

| Id | Level | Rule | Fails | Passes |
|---|---|---|---|---|
| REVIEW-REPLY-PHI | block | A public reply never confirms the reviewer is or was a patient and never mentions a visit, appointment, treatment, procedure, records, bill, insurance or anything from the review | "We're sorry your visit was frustrating; our records show you arrived late." | "Thank you for taking the time to share this. We take every concern seriously and would like to talk it through. Please call our office manager, Lena, at (608) 555-0182." |
| REVIEW-REPLY-CARE | block | Checked with `--platform review_reply` (every reply the skill drafts): no care word at all, even in a kind reply. Patient, visit, appointment, the wait, minutes, the front desk, billing, insurance, any service or body part (crown, cleaning, gums, tooth, smile), "your case", "your new ...", "next visit", "see you soon", "Dr." plus a name, "remembers you", "last Tuesday", the reviewer's name | "Thank you so much for the kind words, Jane! We are so glad your new crown feels great. See you at your next cleaning!" | "Thank you for the kind words. It means a lot to our whole team." |

REVIEW-REPLY-PHI runs on any text that reads like a reply (feedback,
sorry, apology words); REVIEW-REPLY-CARE runs only on replies checked as
`review_reply`, where it needs no complaint word, so a warm reply to a
5-star review is held to the same rule as an answer to a 1-star one.

A patient who posts about themselves does not give the practice permission
to discuss them (45 CFR 164.502(a)). HHS Office for Civil Rights settled
with two dental practices over review replies:

- **Elite Dental Associates**, Dallas: $10,000 and a two-year corrective
  action plan, announced October 2, 2019; replies on Yelp disclosed a
  patient's last name, details of her treatment plan, insurance and
  cost.
- **New Vision Dental** (B. Brandon Au, DDS), California: $23,000 and a
  two-year corrective action plan, announced December 14, 2022; Yelp replies
  gave patients' full names where the reviewers had used Yelp nicknames,
  and details of their visits and insurance.

Both amounts, dates, the two-year terms and the disclosures were read
2026-12-04 in the HHS resolution agreements and press release (Elite) and
the HHS agreement page and resolution agreement (New Vision); hhs.gov
returns 403 to scripts, so the Internet Archive copies of the hhs.gov pages
and the hhs.gov PDF were read. Both agreements cite 45 CFR 164.502(a). The regex catches the common
phrasings; the skill also reads every reply against the full list in
`dental-benefits-countdown`, because a hint ("we fixed it the same day")
can confirm a patient without any listed word.

## Before and after

| Id | Level | Rule | Fails | Passes |
|---|---|---|---|---|
| BEFORE-AFTER | block | A before and after (with photos, a smile, results, a case or a name nearby; "brush before and after practice" is not one) needs the authorization line and a line that results vary | "Before and after: Mia's smile makeover" | the photos covered by a `consent.md` entry, "Results vary. Shared with their written permission." |

A before and after is a patient's mouth plus a promise of a result: 45 CFR
164.508 for the photo; ADA Code 5.F.2(c) ("an unjustified expectation about
results the dentist can achieve") and FTC Endorsement Guides (16 CFR 255.2)
for the result. No retouching, same lighting and angle, the same patient.

## Claims: painless, guaranteed, permanent, best

ADA Code 5.F: no dentist shall advertise "including via social media, in a
manner that is false or misleading in any material respect." Advisory
Opinion 5.F.2 lists statements to avoid, among them those "likely to create
an unjustified expectation about results" and objective superiority claims
"not subject to reasonable substantiation". FTC Act section 5 asks health
claims to rest on competent and reliable scientific evidence.

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| CLAIM-PAINLESS | block | No "painless", "pain-free", "won't feel a thing" | "Pain-free cleanings for everyone" | "Tell us if you're nervous: we numb, we go slow, we stop when you raise a hand." |
| CLAIM-GUARANTEE | block | No guaranteed result, "100% success" | "Implants guaranteed" | "Here's what an implant involves and how we follow up." |
| CLAIM-PERMANENT | block | No "permanent", "lasts forever", "lifetime smile" (the anatomy terms "permanent teeth", "adult (permanent) teeth", "permanent ones" are fine) | "A permanent fix for missing teeth" | "With good care, a crown can serve for years; here's how to help it." |
| CLAIM-SUPERIOR | flag | "Best dentist in town", "#1 dental office", "most advanced" need proof shown in the post | "Best dentist in town!" | a specific fact from `facts.md`: "3D (CBCT) imaging in the office since 2024" |

## Specialist wording (ADA 5.H, 5.I)

ADA Code 5.H: a dentist may announce as a specialist in a specialty
recognized by the National Commission on Recognition of Dental Specialties
and Certifying Boards (or one recognized under the standards of the
dentist's own jurisdiction), only with the education it requires, and
should use "specialist in". The 12 recognized specialties (NCRDSCB list and
ADA Code 5.H, both read 2026-12-04): dental anesthesiology, dental public health,
endodontics, oral and maxillofacial pathology, oral and maxillofacial
radiology, oral and maxillofacial surgery, oral medicine, orofacial pain,
orthodontics and dentofacial orthopedics, pediatric dentistry, periodontics,
prosthodontics. The three newest are dental anesthesiology (definition
adopted March 2019), oral medicine and orofacial pain (September 2020);
**none was recognized in 2025**: the 2025 edition of the ADA Code only added
those three to the list in 5.H (ADA News, February 24, 2025).
ADA Code 5.I: general dentists announcing services "shall also state that
the services are being provided by general dentists" and must avoid
anything that expresses or implies specialization.

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| SPECIALIST-CLAIM | flag | "specialist", "specializing in", "board-certified", "practice limited to", and implied specialty: "cosmetic dentist", "implant expert", "implantologist" (ADA 5.I) | "We specialize in implants" (general dentist) | "We place implants." plus the provider statement |
| SPECIALTY-NOT-RECOGNIZED | block | Specialist in an area that is not a recognized specialty (cosmetic, implants, sedation, TMJ, holistic, family...) | "Dr. Sample is Example's implant specialist" | "Dr. Sample places implants. Dr. Maya Sample, DDS, is a general dentist." |
| GENERAL-DENTIST-SERVICES | fix | A post announcing implants, root canals, aligners, braces, extractions, gum treatment, veneers, crowns, dentures, sedation... carries the profile's `provider_statement` | "Now offering same-day crowns!" | appended: "Dr. Maya Sample, DDS, is a general dentist." |

`practice_type` in the profile decides how a SPECIALIST-CLAIM flag is
handled: `general` means it is always rewritten; a recognized specialty
means "specialist in <that specialty>" may stay and satisfies the services
rule. A general dentist may announce a certification or diplomate status
in a non-specialty area only under ADA 5.I.1: the credentialing body
requires a full-time advanced program of at least 12 months, training and
experience, and an oral and written exam; the dentist says they are a
general dentist; and the post says "[area] is not recognized as a specialty
area by the National Commission on Recognition of Dental Specialties and
Certifying Boards or [your state]". A specialist announcing such a
credential follows ADA 5.H.2. The writer asks before using one.

## Health claims and fluoride (ADA 5.F.7, 2025)

ADA Advisory Opinion 5.F.7, Social Media (new in the 2025 edition; ADA News,
February 24, 2025): advertising that "promises superior results or makes
claims that the product or service featured is safe and efficacious without
scientific evidence" is false or misleading; it names statements on the
safety and efficacy of fluoride without studies to back them, holistic
claims and services "that claim to remove toxic substances from the body",
and requires influencers to disclose paid partnerships. Two older
opinions cover the same claims: 5.A.1 (removing amalgam fillings from a
non-allergic patient "for the alleged purpose of removing toxic substances
from the body", at the dentist's recommendation alone, is unethical) and
5.A.2 (representing that treatment can "diagnose, cure or alleviate"
disease without accepted scientific knowledge or research).

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| UNSUBSTANTIATED-HEALTH | block | No detox, "toxic fillings", cures, "reverse cavities", "regrow enamel" | "Detox your body by removing toxic fillings" | drop the claim; explain the service on its own terms |
| FLUORIDE-CLAIM | flag | A fluoride safety or danger statement names its source | "Fluoride is toxic." / "Fluoride is totally safe." | "The ADA recommends fluoride toothpaste for everyone with teeth (source: ADA MouthHealthy)." |

## Influencers and fee splitting (ADA 4.E.1, 2025)

ADA Code 4.E bars rebates and split fees. Advisory Opinion 4.E.1, amended
for 2025: a dentist who pays an advertising or marketing vendor "a specific
amount or percentage of professional fees collected" is fee splitting,
"This includes 'social media coupons' and 'social media influencers'", and
the same holds when "an influencer or a current, past, or prospective
patient" is paid that way.

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| FEE-SPLIT-INFLUENCER | flag | An influencer, ambassador or patient paid per patient or by a share of fees; per-patient referral rewards | "Influencers: earn 10% for every new patient you send" | a flat fee for the promotion, disclosed (#ad, Paid partnership); check your state board on referral rewards |

Paid partners always disclose (common rule FTC-UNDISCLOSED-PAID, 16 CFR
255.5; and 5.F.7).

## Offers, prices and insurance

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| OFFER-CONDITIONS | flag | A price or a free service says who qualifies, what is included and what is not | "New patient special: $99 exam and cleaning" | "... for new patients without dental insurance; includes the exam, cleaning and routine X-rays; does not include treatment of gum disease." |
| INSURANCE-WAIVER | flag | No "we waive your copay or deductible", "no out of pocket" | "We waive your copay!" | drop it; talk about payment options you really have |

ADA Code 5.B.1: accepting a plan's payment as payment in full without
telling the plan that the patient's part will not be collected is
overbilling. ADA 5.F.2(b): omitting a fact needed to keep a statement from
misleading. State rules on fee advertising vary and are **not verified** one
by one.

## The benefits deadline

| Id | Level | Rule | Fails | Fix |
|---|---|---|---|---|
| BENEFITS-RESET-HEDGE | fix | A benefits deadline is never stated as true for every plan | "Your dental benefits reset Dec 31. Use it or lose it!", "Don't let your benefits go to waste. Book before Dec 31!" | "If your dental plan runs on the calendar year, ..." and the appended line "Plans differ: some reset on another date, and a few carry part of the unused maximum forward. Check your plan document or ask your employer." |

What is supported: ADA MouthHealthy ("Use Dental Insurance Before the End of
the Year", read 2026-11-19, re-read 2026-12-04) says "Many insurance companies have a benefit
deadline of December 31", that unused benefits "don't roll over into the
New Year for most dental plans", and that "some plans may end at different
times of the year". No national share of calendar-year plans is quoted: we
found no primary survey (**not verified**). Never state a dollar maximum
unless the owner gives one from a specific plan, and never time a
treatment pitch to the deadline.

## Children

| Id | Level | Rule | Fails |
|---|---|---|---|
| CHILD-PATIENT | flag | A child as a patient: a parent's or guardian's authorization (the parent signs as the minor's personal representative, 45 CFR 164.502(g)(3), and 164.508), first name at most, no school, no town | "Her first visit went great! Photo below." |

February posts (National Children's Dental Health Month) are about habits,
not about a named child.

## States

| State | What changes | Status |
|---|---|---|
| All | State dental practice acts and board rules on advertising (specialty wording, fee ads, the dentist's name on ads, testimonials) | vary; **not verified** state by state in this version. Ask your board or association; put your board's rules in `rules.md` |
| All | HIPAA and the ADA Code apply nationwide (the ADA Code to members) | as above |
| Orthodontic wording | "Orthodontist" and "specialist" for a general dentist offering aligners | covered by SPECIALIST-CLAIM; state specialty-advertising laws add to it (not verified one by one) |

## Images

- No AI image of teeth, a smile, a mouth, a patient or a before and after:
  it would read as a real result (ADA 5.F.2(c)). AI images only for an
  abstract seasonal illustration (a snowflake, a pumpkin), labeled
  `aiGenerated` where the network supports it.
- Patient photos only with a `consent.md` HIPAA authorization covering the
  network; staff photos with the staff member's yes (a staff release is not
  a patient authorization).
- Nothing on screen in an office photo: no schedule, no X-ray, no chart, no
  computer monitor, no sign-in sheet.
- Countdown and tips use typeset cards (`images.md`).

## What the check does not cover

State board rules, your plan contracts with insurers, the content of
signed authorizations (the ledger records them; it cannot read the form),
review replies that hint at care without any listed word, and any claim the
regex does not match. Each post's check says what it found; the owner
remains responsible.
