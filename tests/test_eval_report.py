"""Offline checks for the case rubrics and the grading helpers."""
from collections import Counter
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
DESIGN = report.read_json(ROOT / "tests/fixtures/behavior-design.json")
HELDOUT = report.read_json(ROOT / "tests/fixtures/behavior-heldout.json")


def row(arm="baseline", repeat=1, text="Answer\nEND", finished="stop"):
    return dict(id=HARD[0]["id"], arm=arm, repeat=repeat, text=text, finished=finished,
                prompt_tokens=10, completion_tokens=20, seconds=1.0)


class RubricTests(unittest.TestCase):
    def test_every_check_quotes_the_prompt_that_asks_for_it(self):
        self.assertEqual(sorted(c["skill"] for c in HARD), ["design"] * 2 + ["model"] * 2 + ["specify"] * 3)
        self.assertEqual({len(c["criteria"]) for c in CONFLICTS + DESIGN}, {5})
        for case in HARD + CONFLICTS + DESIGN:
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


class JudgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.votes = report.saved_checks()
        cls.run_id, rows = report.LABEL_SOURCES["20261222"]
        cls.verdicts = report.judge_verdicts(report.RUNS / rows)
        cls.key = report.read_json(report.LABELING / "key-20261222.json")

    def label(self, line):
        date, labels = report.parse_labels(line)
        groups, against = report.label_report(self.key, labels, self.votes, self.verdicts, self.run_id)
        return {g["group"]: g for g in groups}, against

    def test_saved_grades_give_the_documented_totals(self):
        total = report.agreed_report(self.votes)[-1]
        self.assertEqual((total["not_met"], total["met"], total["split"]), (347, 2509, 23))
        met, not_met = report.judge_report(self.votes, self.verdicts, self.run_id)
        self.assertEqual((met["PASS"], met["UNCERTAIN"], met["FAIL"]), (327, 10, 6))
        self.assertEqual((not_met["PASS"], not_met["UNCERTAIN"], not_met["FAIL"]), (21, 15, 40))
        with self.assertRaises(SystemExit):
            report.judge_report(self.votes, self.verdicts, "1")

    def test_all_judge_runs_give_the_documented_totals(self):
        total = {"met": Counter(), "not met": Counter()}
        for judged, run in (("50954337585", "50948091050"), ("51331009021", "51237846817"),
                            ("51331095244", "50959682128"), ("51331182188", "51058055397"),
                            ("51331273271", "51061725759"), ("51331344459", "51069048491")):
            for line in report.judge_report(self.votes, report.judge_verdicts(report.RUNS / f"jev-{judged}.jsonl"), run):
                total[line["graders"]].update({k: v for k, v in line.items() if k.isupper()})
        self.assertEqual(total, {"met": dict(PASS=1130, UNCERTAIN=11, FAIL=12),
                                 "not met": dict(PASS=28, UNCERTAIN=19, FAIL=182)})

    def test_page_shows_the_saved_answers_in_the_order_of_the_key(self):
        page = (report.LABELING / "label-20261222.html").read_text(encoding="utf-8")
        items, _ = json.JSONDecoder().raw_decode(page.split("const items=", 1)[1])
        rows = {(r["id"], r["arm"], r["repeat"]): r
                for r in report.read_rows(report.RUNS / f"openrouter-{self.run_id}.jsonl")}
        cases = {c["id"]: c for c in HARD}
        for n, (entry, item) in enumerate(zip(self.key, items, strict=True), 1):
            with self.subTest(question=n):
                place = entry["id"], entry["arm"], entry["repeat"]
                case = cases[entry["id"]]
                self.assertEqual(entry["n"], n)
                self.assertEqual(item, dict(task=case["prompt"], answer=report.body(rows[place]["text"])[0],
                                            check=case["criteria"][entry["check"] - 1]["check"]))
                a, b = self.votes[(self.run_id, *place, entry["check"])][:2]
                judged = self.verdicts[(*place, entry["check"])]
                self.assertEqual(entry["group"], "graders_split" if a != b else
                                 "jev_against_graders" if judged == ("FAIL" if a else "PASS") else
                                 "all_agree_met" if a else "all_agree_not_met")

    def test_a_person_who_sides_with_the_judge(self):
        letter = {"PASS": "Y", "FAIL": "N", "UNCERTAIN": "U"}
        said = [letter[self.verdicts[e["id"], e["arm"], e["repeat"], e["check"]]] for e in self.key]
        groups, against = self.label("LABELS-20261222: " + " ".join(f"{n}{v}" for n, v in enumerate(said, 1)))
        disputed = groups["jev_against_graders"]
        self.assertEqual((disputed["judge"], disputed["grader_a"], disputed["grader_b"]), (8, 0, 0))
        self.assertEqual(against, [e["n"] for e in self.key if e["group"] == "jev_against_graders"])
        for name in ("all_agree_met", "all_agree_not_met"):
            self.assertEqual((groups[name]["judge"], groups[name]["grader_a"], groups[name]["grader_b"]), (5, 5, 5))

    def test_skipped_and_unsure_questions_are_not_counted_as_answers(self):
        groups, _ = self.label(" LABELS-20261222: 1U\n2Y ")
        self.assertEqual((groups["jev_against_graders"]["answered"], groups["jev_against_graders"]["unsure"]), (1, 1))
        self.assertEqual(sum(g["answered"] for g in groups.values()), 1)

    def test_broken_label_lines_are_refused(self):
        for line in ("", "LABELS-20261222:", "LABELS-20261222: 1X", "LABELS-20261222: 1Y 1N",
                     "LABELS-20261222: 25Y", "LABELS-20200101: 1Y", "1Y 2N"):
            with self.subTest(line=line), self.assertRaises(SystemExit):
                self.label(line)


if __name__ == "__main__":
    unittest.main()
