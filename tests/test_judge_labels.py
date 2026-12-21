"""Offline checks for the hand-labeled judge set; no judge model runs here."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ITEMS = json.loads((ROOT / "tests/fixtures/judge-labels.json").read_text(encoding="utf-8"))
RUN = [json.loads(line) for line in (ROOT / "docs/eval-runs/openrouter-50816314241.jsonl").open(encoding="utf-8")]


class JudgeLabelTests(unittest.TestCase):
    def test_shape(self):
        ids = [i["id"] for i in ITEMS]
        self.assertEqual(len(ids), len(set(ids)))
        for item in ITEMS:
            self.assertEqual(set(item), {"id", "kind", "source", "criterion", "assertion", "expected", "output"})
            self.assertIn(item["expected"], {"PASS", "FAIL"})
            self.assertIn(item["kind"], {"real", "omission", "contradiction"})
            self.assertTrue(item["assertion"].endswith("?"))

    def test_more_than_one_requirement_with_both_failure_kinds(self):
        criteria = {i["criterion"] for i in ITEMS}
        self.assertEqual(len(criteria), 10)
        for criterion in criteria:
            kinds = {i["kind"] for i in ITEMS if i["criterion"] == criterion and i["expected"] == "FAIL"}
            self.assertLessEqual({"omission", "contradiction"}, kinds, criterion)

    def test_real_items_quote_the_recorded_run(self):
        texts = {r["text"] for r in RUN}
        real = [i for i in ITEMS if i["kind"] == "real"]
        self.assertEqual(len(real), 90)
        for item in real:
            self.assertIn(item["output"], texts)
        self.assertEqual(sum(i["expected"] == "FAIL" for i in real), 4)

    def test_mutations_change_a_recorded_answer(self):
        texts = {r["text"] for r in RUN}
        for item in ITEMS:
            if item["kind"] != "real":
                self.assertEqual(item["expected"], "FAIL")
                self.assertNotIn(item["output"], texts)


if __name__ == "__main__":
    unittest.main()
