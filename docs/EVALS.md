# Evals

Two kinds of case live in `plugin/evals/`, run with `claude plugin eval` (Claude Code 2.1.322).

- **Behavior cases** (16, two per skill; for example `review-clean-diff-no-manufactured-findings`): a realistic prompt aimed at something a default model may get wrong, an LLM-judged `criteria` grader, and a `skill-fired` grader.
- **Trigger cases** (80, `trigger-<skill>-yes-N` and `trigger-<skill>-no-N`; five of each per skill; queries 1-3 were used to tune descriptions, 4-5 are held out): a prompt that should (yes) or should not (no, a near miss that belongs to a sibling skill) load the named skill, graded only by whether the `Skill` tool was called for it.
- **Held-out cases for Specify, Model and Design** (added 2026-12-21, tag `heldout`, run 2026-12-22): six behavior cases (`specify-trial-limits`, `specify-vague-fast-safe`, `model-loan-lifecycle`, `model-course-catalog`, `design-upload-scan`, `design-email-worker-ownership`) and 40 trigger cases, so these three skills now have eight should-fire and eight near-miss cases each, like the other eight. Each new should-fire and behavior case also has a `wrong-sibling-absent` grader (the closest sibling must not load). Each new near-miss has a `sibling-fired` grader naming the skill that should load instead, except `trigger-model-no-8`, a plain format conversion that no skill should handle. None of these prompts reuse a skill's own example. Run them with `--tag heldout`.

## Running

```text
claude plugin eval ./plugin --trust-plugin -j 4 --max-cost-usd 9 --case '<glob>' --json out.json
```

Add `--ablation none` for a plugin-only run (skill-fired graders then count toward the score). Without it each case also runs a no-plugin baseline. Cases default to 3 runs (the trigger cases set 2). Output goes to `plugin/evals/results/` (ignored by git). On Windows, `--keep-temp` leaves scratch directories in `%TEMP%` that you must delete yourself.

## Results (2026-11-11)

Recorded to keep the claims below honest; the numbers are small and noisy.

**Behavior cases, with and without the plugin, 3 runs each, 16 cases, $7.01.** Criteria passed in 44 of 48 runs with the plugin and 38 of 48 without; mean delta +0.125.

| Skill | With | Without | Note |
| --- | --- | --- | --- |
| investigate | 6 / 6 | 3 / 6 | `investigate-vague-need` 3/3 vs 0/3: the clearest gain |
| analyze | 4 / 6 | 3 / 6 | failures in both arms are answers that add fix suggestions |
| evaluate | 6 / 6 | 5 / 6 | |
| review | 4 / 6 | 3 / 6 | `review-clean-diff-no-manufactured-findings` 1/3 vs 0/3 |
| define, plan, research, validate | all pass | all pass | ceiling: the default model already passes these cases, so they cannot show a gain |

**Trigger cases, plugin only, 2 runs each, 48 cases, about $9.4 over three runs of the suite.** All 24 near-miss cases passed (the skill did not fire when it should not). Of 24 should-fire cases, 21 fired in both runs; the other three never fired: `trigger-review-yes-1` (a bug review of a one-line function), `trigger-validate-yes-2` (a test result with one skipped test, asking whether a criterion can be marked validated), and `trigger-validate-yes-3` (a JSON document checked against two stated requirements). In each the model answered directly.

**Limits.** Three queries per case type per skill, not the roughly 20 recommended; two runs per case; judged by a model. A zero delta on a case does not mean a skill is useless, only that the case is too easy for the baseline.

**Update after tuning (same day).** `validate` and `review` descriptions were extended after the three misses. Re-run: `trigger-review-yes-1` 2/2, `trigger-validate-yes-2` 2/2, `trigger-validate-yes-3` 1/2. Held-out queries (16 new cases, 2 runs): all near-misses passed (32/32 runs) and 31 of 32 should-fire runs fired (`trigger-validate-yes-5` 1/2). Behavior cases after pruning restated rules from the skills (plugin only, 3 runs): criteria 45/48.

**Final size (same day).** 128 trigger cases, eight of each kind per skill. Third run over the first 80: near-misses 40/40, should-fire 39/40. The newest 48 (3 runs): near-misses 72/72, should-fire 62/72 before description changes. All near-miss cases pass. Should-fire cases still below a 0.5 rate: `trigger-evaluate-yes-7` and `trigger-validate-yes-3`.

**Update 2026-11-19 (Claude Code 2.1.325).** The `evaluate` and `validate` descriptions were extended for those two cases. Re-run of only those cases, plugin only, 3 runs each, about $0.56: `trigger-evaluate-yes-7` 3/3, `trigger-validate-yes-3` 3/3. Regression over the 32 `evaluate` and `validate` trigger cases, plugin only, about $5.15: near-misses 47/47 runs (3 runs per case, except `trigger-evaluate-no-7` with 2 because a cost cap cut the batch), should-fire 16/16 (1 run per case, so a weak check). Not re-run: the 96 trigger cases of the other six skills, whose descriptions did not change. The earlier runs were on 2.1.322, so the host version changed along with the descriptions. `trigger-evaluate-yes-7` was a held-out query and is now tuned against.

**Held-out Specify, Model and Design cases, 2026-12-22 (Claude Code 2.1.355, Claude Sonnet 5.6, the evaluator's default model; $8.37 in total).** Rows: `docs/eval-runs/plugin-eval-20261222.jsonl`.

| Skill picking, plugin only, 3 runs per case | Specify | Model | Design | All |
| --- | --- | --- | --- | --- |
| Skill loads when it should | 21 / 21 | 19 / 21 | 21 / 21 | 61 / 63 |
| Skill stays out of near-misses | 18 / 18 | 21 / 21 | 18 / 18 | 57 / 57 |
| The right sibling loads on near-misses | 16 / 18 | 16 / 18 | 15 / 18 | 47 / 54 |

No run loaded a wrong skill: in all nine misses Claude answered without any skill. They are `trigger-design-no-8` (0/3, expected Analyze), `trigger-model-no-3` (1/3, expected Analyze), `trigger-specify-no-5` (1/3, expected Define; one miss hit the two-turn limit while still searching), `trigger-model-yes-4` (2/3) and `trigger-model-yes-8` (2/3). Five of the nine are Analyze not loading for a short cause-from-numbers question. Other runs that hit the turn limit had already loaded a skill.

Behavior, 6 cases, 3 runs per arm: the skill loaded in 17 of 18 runs. The default Haiku judge passed 18 of 18 answers with the plugin and 14 of 18 without. **Do not read that as a gain.** Claude read the four failed answers: `model-loan-lifecycle` run 2 meets every check, so the judge is wrong; both `model-course-catalog` answers mark the two open points as open, though their SQL picks a provisional default; `specify-trial-limits` run 1 recommends a retention period but leaves it undecided. The cases are too easy for this model to show a difference.

**Analyze description extended, 2026-12-22 (same host and model, $2.92).** The description now says to load Analyze first when the user gives a few numbers or events and asks why something changed. Three new cases were written before the edit (`trigger-analyze-yes-9`, `-yes-10`, and `-no-9`, a plain calculation). Rows: `docs/eval-runs/plugin-eval-analyze-20261222.jsonl`.

| Runs in which Analyze loaded | Before | After |
| --- | --- | --- |
| Two new cause-from-numbers cases | 0 / 6 | 6 / 6 |
| `trigger-design-no-8` and `trigger-model-no-3` (Analyze is the right sibling) | 1 / 6 | 6 / 6 |
| New plain calculation (should stay out) | 0 / 3 | 0 / 4 |
| `trigger-analyze-yes-5` (how a B-tree index works) | 2 / 5 | 3 / 6 |

After the edit, one run each: the other seven older Analyze should-fire cases 7 of 7, its eight older near-misses 8 of 8, and Investigate's eight should-fire cases 8 of 8. One run per case is a weak check. Not re-run: the other nine skills' cases. `trigger-analyze-yes-5` was already unreliable on this model and is not fixed.

## Keyless behavior-rubric smoke checks

The regular GitHub Actions unit-test step also checks three behavior rubrics for Specify, Model, and Design. Run `python -m unittest discover -s tests -p 'test_behavior_rubrics.py' -v` to check them alone. It verifies that the grader accepts known-good structured results and rejects deliberately flawed results (such as an invented state transition or a missing acceptance case). This does not call an LLM, evaluate prose, or test skill selection. When comparing a real model with and without a skill, use identical prompts and output constraints, keep the expected answers out of the model context, and score both arms with the same criteria.

## Grading executor runs

`scripts/eval-report.py` works offline on saved rows: `format` for answer format and cost, `blind` to prepare shuffled items without their arm, and `score` for content totals and agreement between two graders. Report format and content separately, and use the `distinct` count as the sample size. In `tests/fixtures/behavior-hard.json`, every rubric check quotes the part of the prompt that asks for it; keep that rule for new cases.

## Advisory Laya decision-model pilot

The separate Laya judge pilot workflow compares five synthetic candidate outputs against a single semantic assertion. It uses a pinned community INT4 ONNX export on CPU with no API credentials. Downloads are verified and cached. Verdicts and timings are recorded even when the judge disagrees with the known labels; the experiment is not a merge gate. The two answer orders must agree and both scores must clear the provisional threshold, otherwise the result is UNCERTAIN. This probes the judge, not fresh skill execution or skill selection.

**Labeled-set calibration, 2026-12-21 ([run 50824657689](https://github.com/bassemZohdy/core-skills/actions/runs/50824657689), rows in `docs/eval-runs/laya-50824657689.jsonl`).** The pilot also scores `tests/fixtures/judge-labels.json`: 112 yes/no items over ten requirements. 90 are real answers from OpenRouter run 50816314241 labeled by Claude in this session (4 FAIL), and 22 are deliberate edits that omit (10) or contradict (12) one requirement. Of 26 expected FAIL items, Laya returned FAIL on 2, UNCERTAIN on 5, and PASS on 19 (all 12 contradictions; 7 of 10 omissions). Of 86 expected PASS items: 71 PASS, 3 UNCERTAIN, 0 FAIL, and 12 skipped because the full-skill Design answers exceed its 512-token input. It says PASS to almost everything, so it must not gate merges or skill changes.

Run locally with the same pinned dependencies listed in the workflow: `bash scripts/fetch-laya-pilot.sh /tmp/laya-pilot` then `python scripts/laya-pilot.py /tmp/laya-pilot`. First inference and later timings are reported separately from model startup.
