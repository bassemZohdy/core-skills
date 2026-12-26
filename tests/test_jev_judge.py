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

    def test_saved_answers_are_asked_per_check_without_their_arm(self):
        cases = jev.checked_cases()
        rows = [dict(id=c["id"], arm=arm, repeat=1, finished=done, text="An answer.")
                for c in cases for arm, done in (("full-skill", "stop"), ("short-control", "length"))]
        got = list(jev.answer_requests(rows, cases))
        self.assertEqual(len(got), len(cases))
        for case, (group, body) in zip(cases, got, strict=True):
            self.assertEqual(body["state"], dict(task=case["prompt"], candidate_output="An answer."))
            self.assertEqual(len(body["questions"]), len(case["criteria"]))
            self.assertEqual(len(jev.read_answers(group, answer(group))), len(group))
            for secret in ("full-skill", case["id"], case["trap"]):
                self.assertNotIn(secret, json.dumps(body, ensure_ascii=False))

    def test_every_graded_run_after_the_easy_ones_can_be_judged(self):
        cases = jev.checked_cases()
        for path in sorted(jev.RUNS.glob("blind-grades-*.jsonl")):
            # Claude runs are saved under their own name, free ones as openrouter-<run>.
            run = path.name.removeprefix("blind-grades-")
            saved = jev.RUNS / (run if run.startswith("claude-") else f"openrouter-{run}")
            rows = [json.loads(line) for line in saved.read_text(encoding="utf-8").splitlines()]
            with self.subTest(run=saved.name):
                self.assertEqual(len(list(jev.answer_requests(rows, cases))), sum(r["finished"] == "stop" for r in rows))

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
