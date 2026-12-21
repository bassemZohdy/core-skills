"""Offline checks for the behavior graders; these do not run a model."""
import copy
import json
from pathlib import Path
import unittest

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "behavior-smoke.json"


def grade(raw, expected):
    """Compare structured facts as sets, never infer them from prose."""
    try:
        actual = json.loads(raw)
    except (ValueError, TypeError):
        return ["invalid JSON"]
    if not isinstance(actual, dict) or set(actual) != set(expected):
        return ["unexpected or missing output fields"]
    failures = []
    for field, wanted in expected.items():
        values = actual[field]
        if not isinstance(values, list) or any(not isinstance(x, str) for x in values):
            failures.append(f"{field}: expected a list of strings")
        elif len(values) != len(set(values)) or set(values) != set(wanted):
            failures.append(f"{field}: incorrect, missing, or duplicate facts")
    return failures


class BehaviorRubricTests(unittest.TestCase):
    def test_golden_and_mutations(self):
        cases = json.loads(FIXTURES.read_text(encoding="utf-8"))
        self.assertEqual(len({x["id"] for x in cases}), len(cases))
        self.assertEqual({x["skill"] for x in cases}, {"specify", "model", "design"})
        for case in cases:
            expected = case["expected"]
            with self.subTest(case=case["id"]):
                self.assertEqual(grade(json.dumps(expected), expected), [])
                for mutation in case["negative"]:
                    actual = copy.deepcopy(expected)
                    actual.update(mutation["replace"])
                    self.assertTrue(grade(json.dumps(actual), expected), mutation["why"])
                self.assertTrue(grade("not json", expected))
                self.assertTrue(grade("[]", expected))
                self.assertTrue(grade(json.dumps(dict(expected, implementation=["invented"])), expected))


if __name__ == "__main__":
    unittest.main()
