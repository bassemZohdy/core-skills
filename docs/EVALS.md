# Evals

How the skills are tested and what came out. Raw rows are in `docs/eval-runs/`.

| Question | Tool | Cases |
| --- | --- | --- |
| Does the host load the right skill? | `claude plugin eval` | 179 trigger cases in `plugin/evals/` |
| Does the skill improve the answer? | `claude plugin eval`; the free executor | 22 behavior cases in `plugin/evals/`; 35 cases in `tests/fixtures/behavior-*.json` with several checks each |
| Can a small model do the grading? | Laya and Jev pilots | 112 labeled answers in `tests/fixtures/judge-labels.json` |

- **Behavior cases** (two per skill): a realistic prompt aimed at something a default model may get wrong, an LLM-judged `criteria` grader, and a `skill-fired` grader.
- **Trigger cases** (`trigger-<skill>-yes-N` and `trigger-<skill>-no-N`, eight of each per skill; Analyze has ten and nine): a prompt that should, or should not, load the named skill. A `no` case is a near miss that belongs to a sibling. For the first eight skills, queries 1-3 were used to tune the descriptions. Cases with the tag `heldout` also check the sibling: `wrong-sibling-absent` on should-fire and behavior cases, `sibling-fired` on near-misses.

## Running

```text
claude plugin eval ./plugin --trust-plugin -j 4 --max-cost-usd 9 --case '<glob>' --json out.json
```

Add `--ablation none` for a plugin-only run (skill-fired graders then count toward the score). Without it each case also runs a no-plugin baseline. `--case` takes one simple glob, without brace lists. Cases default to 3 runs (some trigger cases set 2). Output goes to `plugin/evals/results/` (ignored by git). On Windows, `--keep-temp` leaves scratch directories in `%TEMP%` that you must delete yourself.

## Results on Claude Code

The numbers are small and noisy. The first runs are from 2026-11-11 on Claude Code 2.1.322.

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
| Two new cause-from-numbers cases | 0 / 6 | 8 / 8 |
| `trigger-design-no-8` and `trigger-model-no-3` (Analyze is the right sibling) | 1 / 6 | 6 / 6 |
| New plain calculation (should stay out) | 0 / 3 | 0 / 4 |
| `trigger-analyze-yes-5` (how a B-tree index works) | 2 / 5 | 3 / 6 |

After the edit, one run each: the other seven older Analyze should-fire cases 7 of 7, its eight older near-misses 8 of 8, and Investigate's eight should-fire cases 8 of 8. One run per case is a weak check. Not re-run: the other nine skills' cases. `trigger-analyze-yes-5` was already unreliable on this model and is not fixed.

**The rule-conflict steps of Specify and Model on Claude, 2026-12-26 (Claude Sonnet 5.6 through Claude Code 2.1.358, $1.03).** Specify's step came with 0.1.3 and Model's with 0.1.4, both tested only on the free executor until now. Same prompts as there, three answers per case and side, 60 in total. **On Claude the steps show no gain, and Model's step may do a little harm.** Four of six marks are met.

| Answers | Before the step | With the step | Mark set before the run |
| --- | --- | --- | --- |
| Specify: name the real conflict | 10 of 12 | 10 of 12 | no fewer than before: met |
| Specify: keep the settled rules settled | 12 of 12 | 12 of 12 | at most 1 fewer: met |
| Model: name the real clash | 9 of 9 | 9 of 9 | no fewer than before: met |
| Model: apply the "at any time" rule in every open state | 18 of 18 | 18 of 18 | at most 1 fewer: met |
| Model: report a clash that is not there | 2 of 6 | 3 of 6 | at most 1: **missed** |
| Both: meet every check | 26 of 30 | 25 of 30 | no fewer than before: **missed** |

- **Why there is no gain:** Claude already names these conflicts without the steps. On the same cases the free model named 3 of 20 (Specify) and 2 of 15 (Model) without them, and 18 of 20 and 13 of 15 with them. The cases are too easy for Claude to show a gain.
- **The false clash is one case,** `model-repair-request`: the successor takes over when a caretaker leaves, so someone is always in charge. With the step, all three answers say that this rule breaks if there is no successor. Without it, no answer calls it a clash, but two list it as an open question, which the check also counts as wrong. For the reader the difference is one unneeded question.
- **The four other failed answers are all `specify-tool-lending`,** two on each side: they let the reservation win over the extension without saying that the two rules collide.
- **Cost:** 12% more output tokens on Specify (937 against 838 per answer) and 21% more on Model (1,398 against 1,155). Claude runs past 300 words in 46 of 60 answers, about as often with the steps as without.
- Two blind graders agreed on all 306 checks. Three answers per case is a small sample, and Claude wrote the wording, the cases, the answers and the grades. The skill text was put into the prompt, so this says nothing about whether the skill loads. Rows: `claude-20261226.jsonl` (`skill-before` is the old text, `full-skill` the current one), grades: `blind-grades-claude-20261226.jsonl`, script: `scripts/claude-execution-pilot.py`.

## Results on the free executor

One free model (`nvidia/nemotron-3.5-super-vl:free`) answers the same prompt in several arms: **baseline** (no skill), **short control** (two or three sentences of advice) and **full skill**. The skill is put in the prompt, so this says nothing about skill picking. Since Dec 22 every arm gets five answers at temperature 0.7, and two Claude graders score them blind to the arm.

| Run (2026) | Cases | Answers that met every check: baseline / short / full |
| --- | --- | --- |
| 50812362219, Dec 21 | 3 smoke | Not usable: 15 of 27 answers were cut off at 850 tokens |
| 50816314241, Dec 21 | 3 smoke | 9 / 9 / 7 of 9 |
| 50826378009, Dec 21 | 3 held-out | 5 / 6 / 6 of 9 |
| 50948091050, Dec 22 | 6 hard | 10-11 of 30 / 5 of 29 / 14-15 of 30 (two graders) |

The two Dec 21 rows show the blind grades. A first grader who knew the arms gave 9 / 7 / 6 and 8 / 6 / 6.

- **No general gain is shown.** On the easy cases the arms are within grader disagreement. The lead on the hard cases comes from one case, `specify-search-precision`.
- **Specify stops invented numbers.** On that case the full skill passed 5 of 5 in every run (25 of 25, trial wordings included); the baseline passed none.
- **Model reports a contradiction more often:** 4 of 5 answers against 0 of 5 on one check of `model-project-membership`.
- **The full skill costs more:** about 7 times the prompt tokens and 1.5 to 2 times the completion tokens on the Dec 21 runs.
- **Five answers per case is noisy.** The short control passed the search case 4, 4 and 0 times out of 5 in three runs, with the same prompt.

### Specify and conflicting rules

Without help, answers apply one of two conflicting rules and say nothing. Three wordings were tried on Specify, Dec 22 and 23.

| Wording | Run | Names the real conflict | Leaves a settled rule open |
| --- | --- | --- | --- |
| None, older cases | 51058055397 | 1 of 10 | 0 of 10 |
| One sentence in an existing step | 50959682128 | 1 of 5 | not measured |
| Its own step | 51061725759 | 8 of 10 | 7 of 10 |
| Its own step, with a limit on what counts | 51069048491 | 10 of 10 | 5 of 10 |
| None, four new cases | 51237846817 | 3 of 20 | 0 of 20 |
| Its own step, with the limit, four new cases | 51237846817 | **18 of 20** | **0 of 20** |

- The last wording missed its pass mark on the older cases (at most 1 settled rule left open) and passed it on the new ones (at least 14 conflicts named and 6 more than before, at most 2 settled rules left open). The maintainer approved it on Dec 23.
- Four of its five false alarms on the older cases are one question: does a premium customer pay for a no-show?
- Its answers use about a quarter more tokens, and 3 of 20 pass the 300-word limit.
- One model. Claude wrote the wording, the cases and the grades. On Claude it shows [no gain](#results-on-claude-code).

### Model and rules that cannot all hold

Model tends to miss that a rule which must always hold can be broken later by something that another rule allows. Three wordings against this were tested on Dec 24 and 25. **The third met every mark and is in the skill.** The first two were dropped: they name far more clashes, but in the refund case they put a plainly allowed withdrawal in doubt. "Current Model" in the tables is the skill before this change.

**Third wording, in the skill since Dec 25.** It first writes an "at any time" rule out for every open state, and only then looks for rules that cannot last. Five new cases were written for it. All have an "at any time" rule that also touches a final state, without saying which wins. Three hold a real clash (bank complaint, studio session, ferry booking) and two do not (repair request, scholarship). Both sides ran on the same day, and no answer was cut off.

| Answers | Current Model | With the third wording | Mark set before the run |
| --- | --- | --- | --- |
| Three new cases with a clash: name it | 2 of 15 | **13 of 15** | at least 11, and 4 more: met |
| All six cases: apply the "at any time" rule in every open state | 21 of 30 | 27 of 30 | at most 2 fewer than current: met |
| `model-refund-request` alone: the same | 2 of 5 | 5 of 5 | at least 3: met |
| Five new cases: keep final states final | 25 of 25 | 25 of 25 | at most 2 fewer than current: met |
| Two new cases without a clash: report one | 1 of 10 | 2 of 10 | at most 2: met, with nothing to spare |
| Five new cases: meet every check | 9 of 25 | **19 of 25** | more than current: met |

- **The harm of the first two did not come back.** All five refund answers allow the withdrawal from Needs attention, and four of them model the wait for the manager as a state.
- **The refund case swings a lot by itself.** With the current skill, 4 or 5 of 5 answers allowed the withdrawal on Dec 22, but only 2 of 5 on Dec 25. The first two wordings were compared with the answers of Dec 22, so part of their harm may have been chance.
- **Still weak:** only 1 of 5 answers on `model-studio-session` meets every check. Three leave out calling off a requested or interrupted session, and two miss that a session which runs over blocks the next one. Both false alarms are on `model-repair-request`: they say that a rule breaks until a successor is named, although the rules say that the successor takes over at that moment.
- **No mark was set for this:** 3 of 5 refund answers keep final states final, against 4 of 5. The other two ask whether a rejected request can still be withdrawn, which the checks of the five new cases allow.
- **Cost:** about a third more output tokens (1,979 against 1,467 per answer) and 149 more prompt tokens. 5 of 30 answers run past 300 words, against 2.
- **On Claude:** no gain, and possibly a little harm ([result](#results-on-claude-code)).
- Two blind graders agreed on all 310 checks. One free model, five answers per case, and Claude wrote the wording, the cases and the grades. Runs 51725978426 (new cases) and 51725992164 (refund case); all grades are in `blind-grades-51725978426.jsonl`.

**The same wording on six older cases (Dec 25, after 0.1.4).** The old and the new skill ran on the same day. This can show harm, but not a fresh gain, because the answers to these cases were read before the wording was written. No harm shows, and every mark is met. Where the two graders differ, both counts are given.

| Answers | Before 0.1.4 | Since 0.1.4 | Mark set before the run |
| --- | --- | --- | --- |
| Four cases with a clash: name it | 8 of 20 | 18 of 20 | at least 14, and no fewer than before: met |
| Two cases without a clash: report one | 0 of 10 | 0 of 10 | at most 2: met |
| Parking and warehouse: treat the settled pair as settled | 10 of 10 | 10 of 10 | at least 8: met |
| Four lifecycle cases: apply the "at any time" rule in every open state | 15 of 20 | 18 or 17 of 20 | at most 2 fewer than before: met |
| Four lifecycle cases: keep final states final | 20 of 20 | 19 of 20 | at most 2 fewer than before: met |
| Six cases: meet every check | 15 of 30 | 24 or 23 of 30 | more than before: met |

- Most of the gain is in `model-parking-permits` (names the clash in 5 of 5, before 1 of 5) and `model-warehouse-orders` (3 of 5, before 0 of 5).
- **Still weak:** some answers list a transition and then ask whether it is allowed. The old skill does this too.
- Output tokens: 1,661 against 1,509 per answer. The graders differ on 1 of 300 checks. Run 51784941285; in its files `full-skill` is the new skill and `candidate` is the **old** one. Grades are in `blind-grades-51784941285.jsonl`.

**First wording, dropped.** It asked, for every allowed event, whether each rule that must always hold is still true, and to report the rules that clash instead of narrowing one. Two blind graders agreed on all checks of the 48 graded new answers.

| Answers | Current Model | With the trial step | Mark set before the run |
| --- | --- | --- | --- |
| Four new cases: name the clash | 11 of 20 | 17 of 20 | at least 14, and 6 more: met |
| Four new cases: treat a settled pair as a clash | 0 of 20 | 0 of 20 | at most 2: met |
| Four new cases: meet every check | 11 of 20 | 17 of 20 | more than current: met |
| `model-refund-request`: keep final states final | 3 of 5 | 1 of 5 | at least 3: **missed** |
| `model-refund-request`: allow withdrawal wherever the rules do | 4 or 5 of 5 | 1 of 5 | none set |

- **What went wrong:** the refund rules say that a customer can withdraw "at any time before it is paid" and that Rejected is final. With the step, answers called this a clash and then also left open, or dropped, a withdrawal that the rules plainly allow (from Needs attention). Whether the Rejected part is a fair clash can be argued; the second part cannot.
- **The gap is smaller than one old case suggested.** The current skill already names the clash in 11 of 20. It misses it most on `model-warehouse-orders` (0 of 5) and `model-parking-permits` (2 of 5).
- One answer per wording was cut off at 4,000 tokens, both on `model-warehouse-orders`, and counts as not met.
- On `model-project-membership` the step changed little: 1 of 5 answers report a lead who leaves other members behind, before and after.
- One model, five answers per case, and Claude wrote the wording, the cases and the grades. Runs 51522541987 (new cases) and 51522553385 (older cases); all grades are in `blind-grades-51522541987.jsonl`.
- The dropped text, placed before "Walk through discriminating examples": "**Check each rule against each change.** For every event or action that the rules allow, ask whether each rule that must always hold is still true afterwards. For example, “every locker has an owner” breaks when “accounts can be closed at any time” is applied to an owner. When a rule breaks, name the event and the rules that cannot all hold, and leave the choice to whoever owns them. Do not make the break disappear by narrowing a rule, exempting a state, or calling the case merely unspecified. It is not a contradiction when a rule states its own exception, or when two rules cover different events; model those as settled." The output line also asked for contradictions, or "none found".

**Second wording, dropped.** It checked only rules that must hold the whole time, and said that settled transitions are not reopened. Four new lifecycle cases were written for it: two with a clash (lab samples, group tour) and two without (party permit, shop returns). Where the two graders differ, both counts are given.

| Answers | Current Model | With the second wording | Mark set before the run |
| --- | --- | --- | --- |
| Four cases with a clash: name it | 8 or 5 of 20 | 17 of 20 | at least 15, and 5 more: met |
| Four new cases: keep both settled lifecycle rules | 15 of 20 | 16 of 20 | at least 17: **missed by one** |
| Two cases without a clash: report one | 0 of 10 | 1 of 10 | at most 2: met |
| Four new cases: meet every check | 13 or 12 of 20 | 16 of 20 | no fewer than current: met |
| `model-refund-request`: allow withdrawal wherever the rules do | 4 or 5 of 5 | 0 of 5 | at least 4: **missed** |
| `model-refund-request`: keep final states final | 3 of 5 | 3 of 5 | at least 3: met |

- **The harm is narrow but it came back.** All five refund answers left out or questioned withdrawal from Needs attention. On `model-shop-returns`, which has the same structure but says that final wins over every other rule, all five were right. The doubt seems to spread from "any time" against "final" when the text does not settle it. A separate agent that saw only the rules also called that wording a clash.
- **The two wordings fail in different ways** (the saved answers, read again on Dec 25). With the first, three of the five refund answers list the withdrawal from Needs attention and then question it. With the second, four leave it out of the list, and none models the wait for the manager as a state, which all five did with the current skill on Dec 22 (one of five on Dec 25). So the check seems to take room from the model itself, not only to spread doubt. The third wording is built on this.
- **Weak spots in the comparison:** the current skill's refund answers are from Dec 22 and were not run again on the same day. Its parking and warehouse answers are from the first test, graded again here. Two trial answers on `model-warehouse-orders` were cut off at 4,000 tokens (one with the current skill) and count as not met.
- The graders differ on 2 of 290 checks of the 58 new answers. One model, five answers per case, and Claude wrote the wording, the cases and the grades. Runs 51581616619 (new cases), 51581627295 and 51585875816 (older cases); all grades are in `blind-grades-51581616619.jsonl`.
- The dropped text, in the same place: "**Check that standing rules stay true.** Some rules must hold the whole time, such as “every locker has an owner”. Meeting such a rule once, at creation or approval, does not keep it true later. For each one, look for an allowed event that would make it false, such as an owner closing their account. If the rules give no way to keep it true, report that they cannot all hold, name the event and the rules, and leave the choice to whoever owns them. Do not narrow a rule to hide this. The check does not reopen what the rules settle: a permission that applies “at any time” covers every state that is not final, and a final state stays final." The output line also asked for given rules that cannot all hold.

### Design and failures followed to their end

A trial wording for Design was tested on Dec 24 and **dropped**: it missed three of the five marks set before the run. It told the model to follow every failure that the request names to its end, and to keep to a length that the user sets. Five new cases were written for it: three with failures to follow (parcel lockers, gift cards, cold-room alarms) and two simple ones, where an extra part is the failure. An answer counts only if both blind graders say that it meets every check.

| Answers | Current Design | With the trial wording | Mark set before the run |
| --- | --- | --- | --- |
| Three new failure cases: meet every check | 12 of 15 | 13 of 15 | at least 10, and 5 more: **missed** |
| `design-seat-holds`: meet every check | 1 of 5 | 2 of 5 | at least 3, and 2 more: **missed** |
| `design-offline-inspections`: meet every check | 5 of 5 | 5 of 5 | at least 4: met |
| Two simple cases: add a part that is not needed | 0 of 10 | 0 of 10 | at most 2: met |
| All seven cases: longer than 300 words | 16 of 35 | 25 of 35 | no more than current: **missed** |

- **The weak spot is one case, not a habit of the skill.** On the new cases the current skill already follows the failures to their end. By the rule set before the run (11 or more of 15), they are too easy to show a gain.
- **On that one case the wording did what it was written for, at a price.** All five answers say what happens after a late callback; with the current skill, 2 or 3 of 5 do not (the graders differ on one). But 2 or 3 of the 5 leave out the check that stops two customers who ask at the same moment, against 1 or 2 before. Five answers are too few to call either one a real change.
- **Answers got longer:** 326 words on average against 297. The line about the user's length did not make up for the extra content.
- One answer with the current skill was cut off at 4,000 tokens (gift cards) and counts as not met. One gift card answer per wording keeps the card charge and gives back the cash; the check asks for the opposite, which can be argued.
- The graders differ on 5 of 345 checks, four of them on `design-seat-holds`. The new cases were not run without the skill, so they do not show whether Design helps at all. One model, five answers per case, and Claude wrote the wording, the cases and the grades. Runs 51617391687 (new cases) and 51617411942 (older cases), same day; all grades are in `blind-grades-51617391687.jsonl`.
- The dropped text, in place of "Trace a representative path and an important boundary or failure case.": "Trace the normal path. Then take every failure, delay, and overlap that the request names, and every requirement that must always hold, and follow each one to its end: what is known at that moment, who acts, and what state the person or record is left in. Naming a mechanism, such as a retry or a lock, is not enough. If a requirement breaks on some path, change the design or state that it cannot be met; do not pass it off as a small risk." The output line also asked for "the outcome of each failure the request names" and ended with "If the user sets a length, stay within it and shorten the rationale before the outcomes."

## Judges

Both were measured on the same 112 labeled answers: 86 that meet the requirement and 26 that do not (4 real failures, 10 omissions and 12 contradictions made by editing good answers). **Neither may gate a merge or a skill change.**

| Judge | Of 26 failures: caught / unsure / passed | Of 86 good answers: passed / unsure / failed / skipped |
| --- | --- | --- |
| Laya INT4, on CPU ([run 50824657689](https://github.com/bassemZohdy/core-skills/actions/runs/50824657689)) | 2 / 5 / 19 | 71 / 3 / 0 / 12 |
| Jev `jev-1.16.0` ([run 50948740632](https://github.com/bassemZohdy/core-skills/actions/runs/50948740632)) | 21 / 4 / 1 | 86 / 0 / 0 / 0 |

- **Laya** says PASS to almost everything.
- **Jev** is good on Specify and poor on Model. It was then asked about all 1,394 checks of the six runs of Dec 22 and 23. Where all graders agree:

| Skill checked | Failures: caught / unsure / passed | Met checks: passed / unsure / failed |
| --- | --- | --- |
| Specify | 164 / 6 / **9** of 179 | 907 / 2 / 10 of 919 |
| Model | 13 / 6 / **16** of 35 | 94 / 6 / 1 of 101 |
| Design | 5 / 7 / **3** of 15 | 129 / 3 / 1 of 133 |
| All | 182 / 19 / **28** of 229 | 1130 / 11 / 12 of 1153 |

- **Naming a rule conflict in Specify answers is Jev's best check:** it caught 117 of the 118 answers that miss the conflict and passed all 42 that name it. It is a cheap first pass for that test.
- **What it misses:** answers that say the right thing in one place and undo it in another, for example a stated rule that later appears as undecided. All seven false passes of Dec 23 are of this kind. On Model, 9 of 16 are one check: an archived project with no members cannot have a lead.
- **Still no gate.** The mark set before the Dec 23 runs was at most 1 in 20 failures passed. Jev met it with nothing to spare (7 of 153), and those answers are all Specify; over all skills it passes 1 in 8.
- Jev runs and the answers they judged: 50954337585 on 50948091050; 51331009021 on 51237846817; 51331095244 on 50959682128; 51331182188 on 51058055397; 51331273271 on 51061725759; 51331344459 on 51069048491. The five of Dec 23 used 211,688 input tokens, under one US cent.
- **There are now enough real failures, but few kinds.** The seventeen blind-graded runs up to Dec 26 hold 3,185 single checks: the graders agree on 356 as not met and 2,806 as met, and split on 23. The failures cover 45 different checks, and 99 of them come from two (naming the conflict in `specify-cancellation-notes` and in `specify-message-retention`), so report results per check as well.
- **The Claude graders are mostly consistent, which does not make them right.** Fifty-nine answers were graded again by new graders in a later batch: 273 of 280 checks kept their verdict. The 7 that changed are all on Model, mostly on whether an answer presents its own exemption as a given rule, and on how clearly it has to say that rules clash. All graders are Claude and use the same rubric.
- **No person has checked Claude's grading.** Every label in the judge set and every blind grade is Claude's. The maintainer closed the task for a second opinion on Dec 24 (D7 in `TODO.md`). The page for it is kept: `docs/labeling/label-20261222.html` asks a person 24 yes/no questions; `key-20261222.json` maps the numbers back and should not be opened first. The sample is weighted toward disputed checks (6 where the Claude graders disagree, 8 where Jev contradicts both, 5 met and 5 unmet where all agree), so report it per group, not as one accuracy. `python scripts/eval-report.py labels "LABELS-20261222: ..."` does that: per group, how often each grader and Jev side with the person.
- Run Laya locally with the versions pinned in its workflow: `bash scripts/fetch-laya-pilot.sh /tmp/laya-pilot`, then `python scripts/laya-pilot.py /tmp/laya-pilot`.
- Removed on Dec 22, kept in Git history at `13f9576`: the Groq pilot (HTTP 403 on every call) and the SmolLM2 pilot (too small to judge quality).

## Checks without a model

`python -m unittest discover -s tests` also checks the graders and fixtures. `test_behavior_rubrics.py` confirms that the smoke grader accepts good structured results and rejects flawed ones, such as an invented state transition. `test_eval_report.py` confirms that every check quotes the prompt that asks for it; keep that rule for new cases. None of this calls a model or tests skill picking.

`scripts/eval-report.py` works offline on saved rows: `format` for answer format and cost, `blind` to shuffle the answers and hide their arm, `score` for totals and the agreement of two graders, `agreed` for the checks on which all graders agree, `judge` to compare saved Jev rows with them, and `labels` for a person's answers. Report format and content separately, and use the `distinct` count as the sample size.
