"""Offline checks for the OpenRouter pilot's prompts and settings; no request is sent."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "openrouter_pilot", ROOT / "scripts" / "openrouter-execution-pilot.py")
pilot = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pilot)
CASES = json.loads((ROOT / "tests/fixtures/behavior-smoke.json").read_text(encoding="utf-8"))


class OpenRouterPilotTests(unittest.TestCase):
    def test_every_arm_shares_contract_and_task(self):
        for case in CASES:
            prompts = {arm: pilot.build_prompt(ROOT, case, arm) for arm in pilot.ARMS}
            for arm, prompt in prompts.items():
                with self.subTest(case=case["id"], arm=arm):
                    self.assertTrue(prompt.startswith(pilot.BASE))
                    self.assertEqual(prompt.count(pilot.CONTRACT), 1)
                    self.assertTrue(prompt.endswith("## Task\n" + case["prompt"]))
            self.assertNotIn(pilot.CONTROL[case["skill"]], prompts["baseline"])
            self.assertIn(pilot.CONTROL[case["skill"]], prompts["short-control"])
            skill = (ROOT / "plugin/skills" / case["skill"] / "SKILL.md").read_text()
            self.assertIn(skill, prompts["full-skill"])

    def test_expected_answers_stay_out_of_prompts(self):
        for case in CASES:
            for arm in pilot.ARMS:
                prompt = pilot.build_prompt(ROOT, case, arm)
                self.assertNotIn('"expected"', prompt)
                self.assertNotIn('"negative"', prompt)

    def test_heldout_cases_send_only_id_skill_and_prompt(self):
        cases = pilot.load_cases(ROOT, "behavior-heldout.json")
        self.assertEqual({c["skill"] for c in cases}, {"specify", "model", "design"})
        for case in cases:
            self.assertEqual(set(case), {"id", "skill", "prompt"})
            for arm in pilot.ARMS:
                prompt = pilot.build_prompt(ROOT, case, arm)
                self.assertNotIn("PASS only if", prompt)
        with self.assertRaises(SystemExit):
            pilot.load_cases(ROOT, "../../secrets.json")

    def test_heldout_prompts_differ_from_skill_examples(self):
        for case in pilot.load_cases(ROOT, "behavior-heldout.json"):
            skill = (ROOT / "plugin/skills" / case["skill"] / "SKILL.md").read_text()
            self.assertNotIn("case", case["prompt"].lower().split())
            self.assertNotIn(case["prompt"][:40], skill)

    def test_repeats_can_differ(self):
        self.assertGreater(pilot.TEMPERATURE, 0)
        self.assertGreaterEqual(pilot.REPEATS, 5)

    def test_hard_cases_keep_rubric_and_trap_out_of_prompts(self):
        for name in ("behavior-hard.json", "behavior-conflicts.json", "behavior-design.json"):
            source = json.loads((ROOT / "tests/fixtures" / name).read_text(encoding="utf-8"))
            for case, sent in zip(source, pilot.load_cases(ROOT, name), strict=True):
                self.assertEqual(set(sent), {"id", "skill", "prompt"})
                for arm in pilot.ARMS:
                    prompt = pilot.build_prompt(ROOT, sent, arm)
                    self.assertNotIn(case["trap"], prompt)
                    for criterion in case["criteria"]:
                        self.assertNotIn(criterion["check"], prompt)

    def test_a_run_can_be_limited_to_named_cases(self):
        got = pilot.load_cases(ROOT, "behavior-hard.json", "design-seat-holds, specify-search-precision")
        self.assertEqual([c["id"] for c in got], ["specify-search-precision", "design-seat-holds"])
        with self.assertRaises(SystemExit):
            pilot.load_cases(ROOT, "behavior-hard.json", "no-such-case")

    def test_a_run_can_be_limited_to_named_arms(self):
        self.assertEqual(pilot.choose_arms(), pilot.ARMS)
        self.assertEqual(pilot.choose_arms("candidate, full-skill"), ("full-skill", "candidate"))
        with self.assertRaises(SystemExit):
            pilot.choose_arms("full-skill,judge")

    def test_candidate_changes_only_the_named_text(self):
        self.assertEqual(pilot.candidate_text("a b c", [["b", "x"], ["c", "c d"]]), "a x c d")
        for skill in ("a c", "a b b"):
            with self.assertRaises(SystemExit):
                pilot.candidate_text(skill, [["b", "x"]])

    def test_saved_trial_wordings_fit_the_current_skills(self):
        for path in (ROOT / "tests/fixtures").glob("candidate-*.json"):
            case = dict(skill=path.stem.removeprefix("candidate-"), prompt="Task")
            with self.subTest(file=path.name):
                self.assertNotEqual(pilot.build_prompt(ROOT, case, pilot.CANDIDATE),
                                    pilot.build_prompt(ROOT, case, "full-skill"))

    def test_unknown_arm_is_refused(self):
        with self.assertRaises(ValueError):
            pilot.build_prompt(ROOT, CASES[0], "judge")

    def test_request_settings_are_shared_and_zero_price(self):
        bodies = [pilot.request_body(pilot.build_prompt(ROOT, CASES[0], arm), 42) for arm in pilot.ARMS]
        self.assertEqual({b["max_tokens"] for b in bodies}, {pilot.MAX_TOKENS})
        for body in bodies:
            self.assertEqual(body["temperature"], pilot.TEMPERATURE)
            self.assertEqual(body["provider"]["only"], ["nvidia"])
            self.assertFalse(body["provider"]["allow_fallbacks"])
            self.assertEqual(body["provider"]["max_price"], {"prompt": 0, "completion": 0})
        self.assertGreater(pilot.MAX_TOKENS, 850)

    def test_end_marker_must_be_the_last_line(self):
        self.assertTrue(pilot.complete_answer("Criteria...\nEND\n"))
        self.assertFalse(pilot.complete_answer("Criteria... END"))
        self.assertFalse(pilot.complete_answer("END\nmore text"))
        self.assertFalse(pilot.complete_answer(None))
        self.assertFalse(pilot.complete_answer(""))


if __name__ == "__main__":
    unittest.main()
