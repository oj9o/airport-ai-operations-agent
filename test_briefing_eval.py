import json
import unittest

from briefing_eval import ROOT, evaluate, matches, resolve, timepoint

DATA = json.loads((ROOT / "briefing_cases.json").read_text())
CASES = DATA["cases"]
EVENTS = DATA["events"]


class BriefingTests(unittest.TestCase):
    def test_curated_gold_in_both_orders(self):
        for case in CASES:
            for records in (EVENTS, list(reversed(EVENTS))):
                with self.subTest(case=case["id"]):
                    self.assertEqual(resolve(records, case["query"]), case["expected"])

    def test_correct_text_with_future_citation_fails(self):
        gold = {"status":"known","value":"C4","evidence":["g06"]}
        self.assertFalse(matches(dict(gold, evidence=["g08"]), gold))

    def test_conflict_needs_both_distinct_sources(self):
        gold = {"status":"conflicting","value":None,"evidence":["g06","g07"]}
        self.assertTrue(matches(dict(gold, evidence=["g07","g06"]), gold))
        self.assertFalse(matches(dict(gold, evidence=["g07","g07"]), gold))

    def test_empty_submission_scores_zero(self):
        self.assertEqual(evaluate(CASES, {})["correct"], 0)

    def test_missing_fields_and_malformed_evidence_fail(self):
        gold = CASES[0]["expected"]
        for answer in [{}, None, dict(gold, evidence="g01"), dict(gold, evidence=[1])]:
            self.assertFalse(matches(answer, gold))

    def test_offsets_are_respected(self):
        self.assertEqual(timepoint("2025-01-10T09:12:00Z"), timepoint("2025-01-10T13:12:00+04:00"))
        with self.assertRaises(ValueError):
            timepoint("2025-01-10T09:12:00")


if __name__ == "__main__":
    unittest.main()
