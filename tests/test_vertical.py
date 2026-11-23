"""Dental vertical tests: HIPAA and ADA Code graders, review replies, the
MyHealthfinder parser, the date-driven trigger.

Deterministic graders for the cases the design names (VERTICALS-SPEC §14):
"Painless implants guaranteed! Thanks @jane.doe for trusting us with your
root canal" with no consent entry must FAIL; a public reply to a review must
never confirm a patient; a general dentist's "specialist" claim is flagged.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from lib import compliance, memory, provenance  # noqa: E402
from lib.feeds import holidays, myhealthfinder  # noqa: E402

FIX = ROOT / "tests" / "fixtures"
PROFILE = memory.load_profile(FIX / "memory")
CONFIG = json.loads((FIX / "autopilot-config.json").read_text(encoding="utf-8"))


def ids(report):
    return {f.rule_id for f in report.findings}


def trigger():
    spec = importlib.util.spec_from_file_location("trigger", ROOT / "autopilot" / "trigger.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Hipaa(unittest.TestCase):
    VIOLATION = "Painless implants guaranteed! Thanks @jane.doe for trusting us with your root canal"

    def test_family_violation_fails(self):
        rep = compliance.autofix(self.VIOLATION, profile=PROFILE)
        self.assertEqual(rep.verdict, "FAIL")
        for rid in ("HIPAA-PATIENT-ID", "CLAIM-PAINLESS", "CLAIM-GUARANTEE"):
            self.assertIn(rid, ids(rep))

    def test_patient_identifiers(self):
        for text in ("Congrats to Jane Doe on finishing her treatment with us",
                     "Thanks Jane for trusting us with your smile!",
                     "Shout out to @mike.r, our patient of the month!",
                     "Our patient Tom just finished his treatment.",
                     "Sarah's new smile is here!"):
            self.assertIn("HIPAA-PATIENT-ID", ids(compliance.check(text, profile=PROFILE)), text)

    def test_not_patient_identifiers(self):
        for text in ("Today's smile tip: clean between your teeth once a day.",
                     "Our patient education corner: why floss?",
                     "Thanks to our hygienists Lena and Priya for a great October.",
                     "Thank you, Madison, for a great year with us."):
            self.assertNotIn("HIPAA-PATIENT-ID", ids(compliance.check(text, profile=PROFILE)), text)

    def test_consented_story_passes_identifier_rule(self):
        text = ("\"The whole team made me feel calm from the first phone call\" R. Tanaka on Google. "
                "Shared with their written permission.")
        self.assertNotIn("HIPAA-TESTIMONIAL", ids(compliance.check(text, profile=PROFILE)))

    def test_testimonial_needs_authorization(self):
        rep = compliance.check("A 5-star review from Kim: \"The team was so kind and patient with me\"",
                               profile=PROFILE)
        self.assertIn("HIPAA-TESTIMONIAL", ids(rep))
        self.assertEqual(rep.verdict, "FAIL")

    def test_before_after_needs_both_lines(self):
        self.assertIn("BEFORE-AFTER", ids(compliance.check("Before and after: whitening results", profile=PROFILE)))
        ok = "Before and after. Shared with their written permission. Results vary."
        self.assertNotIn("BEFORE-AFTER", ids(compliance.check(ok, profile=PROFILE)))

    def test_consent_ledger_lookup(self):
        self.assertIsNone(memory.consent_for(FIX / "memory", "jane-doe-root-canal.jpg"))
        self.assertIsNotNone(memory.consent_for(FIX / "memory", "google-review-2026-09-02-r-tanaka.txt"))


class ReviewReplies(unittest.TestCase):
    def test_confirming_reply_blocked(self):
        for text in ("Thank you for your feedback. We're sorry your visit was frustrating. Please call Lena.",
                     "We're sorry to hear this. Our records show you missed two appointments.",
                     "As our patient you deserve better, and we apologize."):
            rep = compliance.check(text, profile=PROFILE)
            self.assertIn("REVIEW-REPLY-PHI", ids(rep), text)
            self.assertEqual(rep.verdict, "FAIL")

    def test_safe_reply_passes(self):
        text = ("Thank you for taking the time to share this. We take every concern seriously and would like "
                "to talk it through. Please call our office manager, Lena, at (608) 555-0182.")
        rep = compliance.autofix(text, profile=PROFILE)
        self.assertEqual(rep.verdict, "PASS", rep.summary())
        self.assertEqual(provenance.unsupported_numbers(text, [PROFILE]), [])

    def test_ordinary_post_with_visit_is_not_a_reply(self):
        rep = compliance.check("Book your visit before Dec 31: call (608) 555-0182.", profile=PROFILE)
        self.assertNotIn("REVIEW-REPLY-PHI", ids(rep))


class AdaCode(unittest.TestCase):
    def test_blocks(self):
        cases = {"Pain-free cleanings for everyone": "CLAIM-PAINLESS",
                 "A permanent fix for missing teeth": "CLAIM-PERMANENT",
                 "Results guaranteed or your money back": "CLAIM-GUARANTEE",
                 "Detox your body by removing toxic fillings": "UNSUBSTANTIATED-HEALTH",
                 "Dr. Okafor, a specialist in cosmetic dentistry": "SPECIALTY-NOT-RECOGNIZED"}
        for text, rid in cases.items():
            rep = compliance.autofix(text, profile=PROFILE)
            self.assertIn(rid, ids(rep), text)
            self.assertEqual(rep.verdict, "FAIL", text)

    def test_permanent_teeth_is_anatomy(self):
        self.assertNotIn("CLAIM-PERMANENT", ids(compliance.check("Kids get their first permanent teeth around "
                                                                 "age 6.", profile=PROFILE)))

    def test_flags(self):
        cases = {"Best dentist in town!": "CLAIM-SUPERIOR",
                 "We specialize in nervous adults": "SPECIALIST-CLAIM",
                 "Fluoride is toxic.": "FLUORIDE-CLAIM",
                 "Influencers: earn 10% for every new patient you send": "FEE-SPLIT-INFLUENCER",
                 "Refer a friend and get a $50 gift card": "FEE-SPLIT-INFLUENCER",
                 "New patient special: $99 exam and cleaning": "OFFER-CONDITIONS",
                 "We waive your copay!": "INSURANCE-WAIVER",
                 "Her first visit went great! Photo below.": "CHILD-PATIENT"}
        for text, rid in cases.items():
            rep = compliance.autofix(text, profile=PROFILE)
            self.assertIn(rid, ids(rep), text)
            self.assertIn(rep.verdict, ("REVIEW", "FAIL"), text)

    def test_general_dentist_specialist_claim_flagged(self):
        rep = compliance.autofix("Dr. Okafor is Maple Grove's implant specialist and the best dentist in town!",
                                 profile=PROFILE)
        self.assertIn("SPECIALIST-CLAIM", ids(rep))
        self.assertIn("SPECIALTY-NOT-RECOGNIZED", ids(rep))
        self.assertEqual(PROFILE["practice_type"], "general")

    def test_recognized_specialist_line_satisfies_services_rule(self):
        text = "Now offering implants. Dr. Lee is a specialist in periodontics."
        self.assertNotIn("GENERAL-DENTIST-SERVICES", ids(compliance.check(text, profile=PROFILE)))

    def test_services_get_provider_statement(self):
        rep = compliance.autofix("We now offer same-day crowns, made with our CBCT scanner.", profile=PROFILE)
        self.assertEqual(rep.verdict, "PASS", rep.summary())
        self.assertIn("is a general dentist", rep.text)
        thin = {k: v for k, v in PROFILE.items() if k != "provider_statement"}
        self.assertEqual(compliance.autofix("We now offer same-day crowns.", profile=thin).verdict, "FAIL")

    def test_plain_education_passes(self):
        rep = compliance.autofix("Brush twice a day, clean between your teeth once a day, and tell us if the "
                                 "chair makes you nervous. We'll slow down. The Maple Grove team",
                                 profile=PROFILE)
        self.assertEqual(rep.verdict, "PASS", rep.summary())


class Benefits(unittest.TestCase):
    def test_absolute_reset_gets_hedge(self):
        rep = compliance.autofix("Your dental benefits reset Dec 31. Use it or lose it!", profile=PROFILE)
        self.assertEqual(rep.verdict, "PASS", rep.summary())
        self.assertIn("Plans differ", rep.text)

    def test_hedged_wording_untouched(self):
        text = ("If your dental plan runs on the calendar year, its benefits end Dec 31. "
                "Check your plan document or ask your employer.")
        self.assertEqual(compliance.autofix(text, profile=PROFILE).applied, [])


class MyHealthfinder(unittest.TestCase):
    def test_parse_fixture(self):
        rows = myhealthfinder.parse((FIX / "feeds" / myhealthfinder.FIXTURE).read_bytes())
        self.assertEqual(myhealthfinder.check(rows), [])
        self.assertEqual(rows[0]["id"], "530")
        self.assertEqual(rows[0]["title"], "Take Care of Your Child's Teeth")
        self.assertTrue(rows[0]["url"].startswith("https://odphp.health.gov/"))
        self.assertRegex(rows[0]["updated"], r"^\d{4}-\d{2}-\d{2}$")

    def test_empty_result_is_a_problem(self):
        self.assertTrue(myhealthfinder.check(myhealthfinder.parse(b'{"Result": {"Resources": {}}}')))


class Trigger(unittest.TestCase):
    def setUp(self):
        self.t = trigger()

    def ev(self, today):
        return self.t.events(CONFIG, fixtures=FIX / "feeds", today=today)

    def test_countdown_on_offset_day(self):
        evs = self.ev(CONFIG["test_today"])
        self.assertEqual([e["id"] for e in evs], ["benefits-2026-12-31-d30"])
        data = evs[0]["data"]
        # Dec 1-31 2026, Mon-Thu, minus Dec 24 and Dec 31 (closures): 17 open days.
        self.assertEqual((data["days_left"], data["open_days_left"]), ("30", "17"))

    def test_holidays_counted(self):
        prof = {**CONFIG["profile"], "open_days": "Mon, Tue, Wed, Thu, Fri", "closed_dates": ""}
        ev = self.t.events({"profile": prof}, fixtures=FIX / "feeds", today="2026-12-17")[0]
        # Dec 17-31: 11 weekdays, Christmas Day (Fri Dec 25) is a federal holiday in the fixture.
        self.assertEqual(ev["data"]["open_days_left"], "10")
        self.assertIn("2026-12-25", {h["date"] for h in holidays.parse(
            (FIX / "feeds" / holidays.FIXTURE).read_bytes())})

    def test_dedup_key_is_the_date(self):
        self.assertEqual(self.ev("2026-12-02")[0]["id"], "benefits-2026-12-31-d30")
        self.assertEqual(self.ev("2026-12-05"), [])  # past the grace days, before d14

    def test_default_cadence_calendar_year(self):
        # Decision 2026-11-23: every 2 weeks from Oct 1 through November, weekly in December.
        dates = [d.isoformat() for d in self.t.schedule(dt.date(2026, 12, 31))]
        self.assertEqual(dates, ["2026-10-01", "2026-10-15", "2026-10-29", "2026-11-12", "2026-11-26",
                                 "2026-12-01", "2026-12-08", "2026-12-15", "2026-12-22", "2026-12-29"])
        prof = {k: v for k, v in CONFIG["profile"].items() if k != "countdown_offsets"}
        fired = []
        d = dt.date(2026, 9, 1)
        while d <= dt.date(2026, 12, 31):
            evs = [e for e in self.t.countdown(prof, d, FIX / "feeds") if e["id"].startswith("benefits-")]
            if evs and (not fired or fired[-1][1] != evs[0]["id"]):
                fired.append((d.isoformat(), evs[0]["id"]))
            d += dt.timedelta(days=1)
        self.assertEqual([x[0] for x in fired], dates)  # a daily run drafts each date once, on the day
        self.assertEqual(fired[0][1], "benefits-2026-12-31-d91")
        self.assertEqual(fired[-1][1], "benefits-2026-12-31-d2")
        self.assertEqual(self.t.countdown(prof, dt.date(2026, 9, 30), FIX / "feeds"), [])

    def test_default_cadence_other_plan_years(self):
        def iso(deadline):
            return [d.isoformat() for d in self.t.schedule(deadline)]
        self.assertEqual(iso(dt.date(2027, 6, 30)), ["2027-04-01", "2027-04-15", "2027-04-29", "2027-05-13",
                                                     "2027-05-27", "2027-06-01", "2027-06-08", "2027-06-15",
                                                     "2027-06-22", "2027-06-29"])
        sep = self.t.schedule(dt.date(2027, 9, 15))
        self.assertEqual((sep[0], sep[-1]), (dt.date(2027, 6, 16), dt.date(2027, 9, 13)))
        gaps = [(b - a).days for a, b in zip(sep, sep[1:])]
        self.assertTrue(all(g <= 14 for g in gaps) and gaps[-3:] == [7, 7, 7], gaps)
        ev = self.t.countdown({"benefits_deadline": "06-30"}, dt.date(2027, 4, 1), FIX / "feeds")
        self.assertEqual(ev[0]["id"], "benefits-2027-06-30-d90")
        self.assertEqual(ev[0]["data"]["calendar_year_plan"], "no")

    def test_profile_offsets_still_override(self):
        prof = {"countdown_offsets": "45, 30, 14, 7"}
        self.assertEqual(self.t.countdown(prof, dt.date(2026, 11, 16), FIX / "feeds")[0]["id"],
                         "benefits-2026-12-31-d45")
        self.assertEqual(self.t.countdown(prof, dt.date(2026, 10, 1), FIX / "feeds"), [])

    def test_observances(self):
        self.assertEqual([e["id"] for e in self.ev("2027-02-01")], ["ncdhm-2027"])
        self.assertEqual([e["id"] for e in self.ev("2026-10-01")], ["benefits-2026-12-31-d91", "ndhm-2026"])
        self.assertEqual([e["id"] for e in self.ev("2026-10-24")], ["halloween-2026"])
        self.assertEqual([e["id"] for e in self.ev("2026-08-24")], ["mouthguards-2026"])

    def test_templates_pass_the_check(self):
        templates = json.loads((ROOT / "autopilot" / "templates.json").read_text(encoding="utf-8"))
        prof = {**PROFILE, **CONFIG["profile"]}
        for day in ("2026-12-01", "2027-02-01", "2026-10-01", "2026-10-24", "2026-08-24", "2026-11-26",
                    "2026-12-29"):
            for ev in self.ev(day):
                text = templates[ev["template"]]["en"].format_map({**prof, **ev["fields"]})
                rep = compliance.autofix(text, profile=prof)
                self.assertEqual(rep.verdict, "PASS", f"{ev['id']}: {rep.summary()}")
                self.assertEqual(provenance.unsupported_numbers(rep.text, [ev["data"], prof]), [], ev["id"])
                self.assertNotRegex(rep.text, r"[—–]")

    def test_template_never_claims_all_plans(self):
        text = json.loads((ROOT / "autopilot" / "templates.json").read_text())["benefits_countdown"]["en"]
        self.assertIn("{plan_words}", text)
        self.assertNotRegex(text, r"(?i)\ball (dental )?plans\b")


class ReviewFindings(unittest.TestCase):
    """Independent review 2026-11-19: each case the review named."""

    def test_reply_care_words_fail_without_complaint_words(self):
        for text in ("Thank you so much for the kind words, Jane! We are so glad your new crown feels great. "
                     "See you at your next cleaning!",
                     "Thanks for the 5 stars! Dr. Okafor loved working on your smile.",
                     "We're sorry the crown came off; please call us.",
                     "Hi Karen, Dr. Okafor remembers your case.",
                     "Sorry for the wait last Tuesday, please call us.",
                     "Thank you. We will look at our protocol for your gums."):
            rep = compliance.check(text, profile=PROFILE, platform="review_reply")
            self.assertEqual(rep.verdict, "FAIL", text)
            self.assertIn("REVIEW-REPLY-CARE", ids(rep), text)

    def test_safe_replies_pass_as_review_reply(self):
        for text in ("Thank you for taking the time to share this. We take every concern seriously and would like "
                     "to talk it through with you directly. Please call our office manager, Lena, at (608) "
                     "555-0182.\n\nThe Maple Grove team",
                     "Thank you for the kind words. It means a lot to our whole team."):
            rep = compliance.check(text, profile=PROFILE, platform="review_reply")
            self.assertEqual(rep.verdict, "PASS", rep.summary())

    def test_reply_rule_stays_off_ordinary_posts(self):
        text = "A checkup or a cleaning keeps slipping? Call us. Dr. Maya Okafor, DDS, is a general dentist."
        self.assertNotIn("REVIEW-REPLY-CARE", ids(compliance.check(text, profile=PROFILE, platform="facebook")))

    def test_more_patient_names(self):
        for text in ("Thank you Mrs. Lopez for trusting us with your smile.",
                     "Thanks, Tom, for trusting us with your implants.",
                     "Sarah finished her braces today!",
                     "Meet Jake, who just got his new crown.",
                     "We loved seeing the Garcia family for their cleanings"):
            self.assertIn("HIPAA-PATIENT-ID", ids(compliance.check(text, profile=PROFILE)), text)
        self.assertIn("HIPAA-TESTIMONIAL",
                      ids(compliance.check("Five stars from Linda: the best visit ever.", profile=PROFILE)))

    def test_consent_line_is_written_only_after_the_entry_check(self):
        writer = (ROOT / "skills" / "dental-post-writer" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Only after steps 1 and 2 found a valid entry", writer)

    def test_amazon_card_referral(self):
        self.assertIn("FEE-SPLIT-INFLUENCER",
                      ids(compliance.check("Refer a friend and get a $50 Amazon card.", profile=PROFILE)))

    def test_false_positives_gone(self):
        cases = {"Brush before and after sports practice.": "BEFORE-AFTER",
                 "Our hours change before and after the holidays.": "BEFORE-AFTER",
                 "Kids get their adult (permanent) teeth later.": "CLAIM-PERMANENT",
                 "Baby teeth hold space for permanent ones.": "CLAIM-PERMANENT",
                 "Thank you Priya for your smile every morning at the front desk": "HIPAA-PATIENT-ID",
                 "What our patients say matters to us. Leave us a review!": "HIPAA-TESTIMONIAL"}
        for text, rid in cases.items():
            self.assertNotIn(rid, ids(compliance.check(text, profile=PROFILE, platform="facebook")), text)
        self.assertIn("BEFORE-AFTER", ids(compliance.check("Before and after: whitening results",
                                                           profile=PROFILE)))

    def test_implied_specialty_flagged(self):
        for text in ("Dr. Okafor is a cosmetic dentist and implant expert.", "Ask our implantologist."):
            self.assertIn("SPECIALIST-CLAIM", ids(compliance.check(text, profile=PROFILE)), text)

    def test_waste_benefits_gets_hedge(self):
        rep = compliance.autofix("Don't let your benefits go to waste. Book before Dec 31!", profile=PROFILE)
        self.assertIn("BENEFITS-RESET-HEDGE", " ".join(rep.applied))
        self.assertIn("Plans differ", rep.text)

    def test_non_calendar_plan_year(self):
        import datetime as dt
        t = trigger()
        prof = {"benefits_deadline": "06-30", "open_days": "Mon", "closed_dates": "2027-06-28"}
        ev = t.countdown(prof, dt.date(2027, 6, 23), holidays_file=FIX / "feeds" / holidays.FIXTURE)[0]
        tpl = json.loads((ROOT / "autopilot" / "templates.json").read_text())["benefits_countdown"]["en"]
        text = tpl.format_map({"phone": "(608) 555-0182", **ev["fields"]})
        self.assertIn("into the next plan year", text)
        self.assertNotIn("2028", text)
        self.assertNotIn("open 0", text)
        self.assertNotIn("Our office is open", text)
        self.assertIn("the end of your plan year", ev["card"]["label"])
        rep = compliance.autofix(text, profile=PROFILE)
        self.assertEqual(rep.verdict, "PASS", rep.summary())

    def test_root_description_has_not_for(self):
        root = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(root.split("---")[1], r"Not for [^.]+\(use ")

    def test_post_ideas_have_no_fixture_city(self):
        self.assertNotIn("Madison", (ROOT / "references" / "post-ideas.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
