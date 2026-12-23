"""Offline checks for the case rubrics and the grading helpers."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("eval_report", ROOT / "scripts" / "eval-report.py")
report = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(report)
HARD = report.read_json(ROOT / "tests/fixtures/behavior-hard.json")
CONFLICTS = report.read_json(ROOT / "tests/fixtures/behavior-conflicts.json")
HELDOUT = report.read_json(ROOT / "tests/fixtures/behavior-heldout.json")


def row(arm="baseline", repeat=1, text="Answer\nEND", finished="stop"):
    return dict(id=HARD[0]["id"], arm=arm, repeat=repeat, text=text, finished=finished,
                prompt_tokens=10, completion_tokens=20, seconds=1.0)


class RubricTests(unittest.TestCase):
    def test_every_check_quotes_the_prompt_that_asks_for_it(self):
        self.assertEqual(sorted(c["skill"] for c in HARD), ["design"] * 2 + ["model"] * 2 + ["specify"] * 3)
        self.assertEqual({len(c["criteria"]) for c in CONFLICTS}, {5})
        for case in HARD + CONFLICTS:
            for criterion in case["criteria"]:
                with self.subTest(case=case["id"], check=criterion["check"]):
                    self.assertGreaterEqual(len(criterion["quote"].split()), 2)
                    self.assertIn(criterion["quote"], case["prompt"])

    def test_heldout_fixture_matches_the_plugin_grader(self):
        for case in HELDOUT:
            folder = ROOT / "plugin/evals" / case["id"]
            self.assertIn(case["rubric"], (folder / "graders/criteria.md").read_text(encoding="utf-8"))
            self.assertIn(case["prompt"], (folder / "prompt.md").read_text(encoding="utf-8"))


class ReportTests(unittest.TestCase):
    def test_format_is_counted_apart_from_content(self):
        rows = [row(text="same words here\nEND"), row(repeat=2, text="same words here\nEND"),
                row(repeat=3, text="w " * 301 + "END"), row(repeat=4, text="cut", finished="length")]
        got = report.format_report(rows)[0]
        self.assertEqual((got["answers"], got["distinct"], got["stopped"], got["end_line"], got["over_word_limit"]),
                         (4, 3, 3, 2, 1))

    def test_recorded_copies_are_not_counted_as_samples(self):
        rows = report.read_rows(ROOT / "docs/eval-runs/openrouter-50816314241.jsonl")
        got = {(r["id"], r["arm"]): r["distinct"] for r in report.format_report(rows)}
        self.assertEqual(got["model-case", "short-control"], 1)
        self.assertEqual(got["design-notifications", "full-skill"], 3)

    def test_blind_items_hide_the_source(self):
        items, key = report.blind_items([row(arm) for arm in ("baseline", "full-skill")] +
                                        [row("short-control", finished="length")], HARD, seed=1)
        self.assertEqual(len(items), 2)
        for item in items:
            self.assertEqual(set(item), {"item", "task", "rubric", "answer"})
            self.assertEqual(item["answer"], "Answer")
            self.assertIn("(5)", item["rubric"])
        self.assertEqual({k[1] for k in key.values()}, {"baseline", "full-skill"})

    def test_score_totals_and_agreement(self):
        key = {"a": ["c", "baseline", 1], "b": ["c", "full-skill", 1]}
        first = [dict(item="a", verdict="PASS"), dict(item="b", verdict="PASS")]
        second = [dict(item="a", verdict="PASS"), dict(item="b", verdict="FAIL")]
        totals, differ = report.score(key, first, second)
        self.assertIn(dict(id="TOTAL", arm="full-skill", passed=[1, 0], graded=1), totals)
        self.assertEqual(differ, ["b"])
        with self.assertRaises(SystemExit):
            report.score(key, first[:1])

    def test_single_checks_are_counted(self):
        key = {"a": ["c", "baseline", 1, 5], "b": ["c", "full-skill", 1, 5]}
        grades = [dict(item="a", verdict="PASS"), dict(item="b", verdict="FAIL", failed=[2, 4])]
        self.assertEqual(report.checks_passed(key, grades), {"baseline": [5, 5], "full-skill": [3, 5]})
        for bad in (dict(verdict="FAIL"), dict(verdict="PASS", failed=[1]), dict(verdict="FAIL", failed=[6])):
            with self.assertRaises(SystemExit):
                report.checks_passed(key, [dict(item="a", **bad)])


if __name__ == "__main__":
    unittest.main()
