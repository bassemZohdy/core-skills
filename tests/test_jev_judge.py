"""Offline checks for the Jev judge client; no request is sent."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("jev_judge", ROOT / "scripts" / "jev-judge.py")
jev = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(jev)
ITEMS = json.loads(jev.LABELS.read_text(encoding="utf-8"))


def answer(group, value=0.9, **over):
    return dict(model=jev.MODEL, answers={f"q{n}": dict(type="noul", noul=value) for n in range(1, len(group) + 1)},
                usage=dict(input_tokens=1, output_tokens=1)) | over


class JevJudgeTests(unittest.TestCase):
    def test_every_item_is_asked_once_without_its_label(self):
        asked = []
        for group, body in jev.requests_for(ITEMS):
            self.assertEqual(set(body), {"model", "state", "questions"})
            self.assertEqual(body["state"], {"candidate_output": group[0]["output"]})
            for item, (name, question) in zip(group, body["questions"].items(), strict=True):
                self.assertRegex(name, r"^q\d+$")
                self.assertEqual(question, dict(type="noul", instructions=item["assertion"], criteria=jev.CRITERIA))
                asked.append(item["id"])
            sent = json.dumps(body)
            for item in group:
                for secret in (item["id"], item["source"], item["criterion"]):
                    self.assertNotIn(secret, sent)
        self.assertEqual(sorted(asked), sorted(i["id"] for i in ITEMS))

    def test_verdict_thresholds(self):
        self.assertEqual([jev.verdict(p) for p in (0.65, 0.64, 0.36, 0.35)],
                         ["PASS", "UNCERTAIN", "UNCERTAIN", "FAIL"])

    def test_bad_answers_stop_the_run(self):
        group = ITEMS[:2]
        self.assertEqual(set(jev.read_answers(group, answer(group)).values()), {0.9})
        for bad in (answer(group, model="jev-latest"), answer(group[:1]), answer(group, value=None), answer(group, value=2)):
            with self.assertRaises(SystemExit):
                jev.read_answers(group, bad)

    def test_summary_keeps_false_passes_and_abstentions_apart(self):
        def row(expected, observed, p):
            return dict(kind="real", criterion="c", expected=expected, observed=observed, probability=p)
        rows = [row("FAIL", "PASS", 0.9), row("FAIL", "UNCERTAIN", 0.5), row("FAIL", "FAIL", 0.1),
                row("PASS", "FAIL", 0.2), row("PASS", "PASS", 0.95)]
        self.assertEqual(jev.summarize(rows)["all"], dict(items=5, expected_fail=3, caught=1, false_passes=1,
                                                          false_fails=1, uncertain_fail=1, uncertain_pass=0))
        self.assertEqual(jev.ranking(rows), 0.6667)


if __name__ == "__main__":
    unittest.main()
