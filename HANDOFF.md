# Core Skills evaluation handoff

Updated 2026-12-22. The action list is in [TODO.md](TODO.md#p1--core-skills-behavior-evaluation-2026-12-21). The evaluation design and commands are in [docs/EVALS.md](docs/EVALS.md).

## Where to resume

- **Priority (maintainer, Dec 22):** make progress and keep everything pushed; leave release work for last. The `v0.1.2` tag and GitHub release are therefore parked. Version `0.1.2` is already on `main`.
- Repository: `bassemZohdy/core-skills`. [PR #22](https://github.com/bassemZohdy/core-skills/pull/22) merged the eleven skills and harness documentation on `main` (merge `cba683826e269454e520216c0ba4496298abeccf`). No marketplace release was made; plugin version remains `0.1.1`.
- [PR #23](https://github.com/bassemZohdy/core-skills/pull/23), branch `test/keyless-skill-rubrics`, holds the pilots, fixtures, held-out cases and results. The maintainer asked for it to be merged into `main` on Dec 21, 2026, as one squash commit. No plugin version bump or marketplace release came with it; the version was still `0.1.1` then. Since Dec 22 the OpenRouter workflow is manual-only.
- **Open work:** an independent second labeler for the judge set (T45). Native routing was measured on Dec 22 ([results](docs/EVALS.md#results-2026-11-11)): the three new skills loaded in 61 of 63 runs where they should, and in none of 57 where they should not. Analyze missed short cause-from-numbers questions (1 of 12 runs); its description was extended the same day and it then loaded in 14 of 14. Plugin version `0.1.2` (Dec 22) carries that wording and the three new skills to installed copies. Do not start a hosted or billed run without the maintainer's approval.
- Keep three questions separate: **content execution** (generate an output), **grading** (check output against criteria), and **routing** (which skill the host loads). Explicitly including a skill in the input does not test native routing. CI green is not a quality verdict.

## Evidence already collected

| Evidence | What it establishes |
| --- | --- |
| [Keyless validation](https://github.com/bassemZohdy/core-skills/actions/runs/50803693778) | The package checker and 38 unit tests passed. The grader unit tests use fixtures, not fresh model outputs. |
| [SmolLM2 controls](https://github.com/bassemZohdy/core-skills/actions/runs/50808165729) | Same three synthetic tasks, baseline/short/full arms and 220-token budget. Eight of nine ran into the cap; concise Specify preserved the facts, while concise Model and Design still failed. SmolLM2 is useful for testing CI plumbing, not for judging skill quality; the pilot was removed Dec 22. No skill was changed based on this. |
| [Laya INT4 advisory run](https://github.com/bassemZohdy/core-skills/actions/runs/50806266371) | Verified cache reuse, no inference API key, about half a second per two-order check. Binary: 2/5 correct, 3 false passes. Four-way: 1/5 correct, 4 abstentions, 0 false passes. Five variants of one criterion only. Not a merge gate. |
| [Groq diagnostic](https://github.com/bassemZohdy/core-skills/actions/runs/50811145360) | Secret was available to the job, but GPT-OSS 120B, models list and Qwen probe all returned 403; cause unclassified, zero comparison outputs. The workflow was removed Dec 22. |
| [OpenRouter run](https://github.com/bassemZohdy/core-skills/actions/runs/50812362219) | 27/27 responses returned through the pinned free endpoint; 15 truncated. See scored results below. Code under test: `d544d5aed043d59572435d7d8ea5b683e0af4a1c`. |

### OpenRouter outcome: Dec 21, 2026

The [job](https://github.com/bassemZohdy/core-skills/actions/runs/50812362219/job/156813465828) returned all 27 API responses from `Nvidia` on `nvidia/nemotron-3.5-super-vl:free`, with reported cost $0 each. Fifteen hit the output limit (`finish_reason: length`), including six with no final text. A pass below requires the response to stop normally and meet the independent content criteria; budget-truncated runs are not quality verdicts. Graded by Claude in this session, which knew each answer's arm (not a human; see the audit section):

| Case | Baseline | Short control | Full skill |
| --- | ---: | ---: | ---: |
| Specify | 3/3 | 0/3 | 0/3 |
| Model | 3/3 | 2/3 | 0/3 |
| Design | 0/3 | 3/3 | 0/3 |
| Total complete passes | 6/9 | 5/9 | 0/9 |

- Specify baseline preserved opt-in, at-most-once per booking, and the open channel in each completed answer. The only normally stopped short-control response introduced an unconditional exactly-one reminder on evaluation, conflicting with the at-most-once rule and its own later suppression rule. The other two short responses were budget-limited.
- Model baseline got both transitions, rejection as terminal, and approved reopening unspecified. Short repeats 1 and 3 did too. Full-skill output often got the core rules in the visible text but every response was cut off.
- Design passed all three short controls: clear state owner, notification retry owner, no automatic case reopen, and no chosen delivery provider. All Design baseline and full-skill responses were budget-limited.

No full-skill response finished normally, so don't claim the full skills reduce quality or select a winner from these pass totals. Before considering a new authorized batch, inspect an appropriate larger shared completion budget (which includes reasoning for this route) and a concise common answer contract, then compare at the same settings. That budget-controlled comparison was then run and graded; see the next section.

### Budget-controlled rerun: Dec 21, 2026

The maintainer approved the run. Commit `08a3fad` was fast-forwarded onto `test/keyless-skill-rubrics`, and [run 50816314241](https://github.com/bassemZohdy/core-skills/actions/runs/50816314241) ([job](https://github.com/bassemZohdy/core-skills/actions/runs/50816314241/job/156827106076)) made exactly one 27-request batch. The other runs on that commit: Validate, SmolLM2 and Laya succeeded; Groq was skipped (parked). The raw rows are kept in [docs/eval-runs/openrouter-50816314241.jsonl](docs/eval-runs/openrouter-50816314241.jsonl), because Actions logs expire.

**Settings, the same in every arm:** `max_tokens` 4000 (was 850), temperature 0, seeds 42–44 (one per repeat), reasoning effort low with the reasoning hidden from the output, NVIDIA only with fallbacks off and zero-price caps. Every arm also gets one shared answer format, placed after the arm text and before the task: at most 300 words, no restating the task, a final line `END`. It covers format only; `tests/test_openrouter_pilot.py` checks that no expected answer reaches the prompt. Request timeout 180 s; job limit 45 min (the earlier job ran about 8 min 50 s against a 9-minute limit).

**Run facts:** all 27 responses came from `Nvidia` / `nvidia/nemotron-3.5-super-vl:free`, reported cost 0, and `finish_reason: stop`. None were truncated. The most used was 1,522 of the 4,000 completion tokens. 26 of 27 ended with the `END` line. Requests took 476.6 s in total; the slowest took 47.7 s. Prompt sizes: about 105–134 tokens for baseline and short control, and 842–1,019 for the full skill.

**Pass rule, set before the run:** a response passes only if it stopped normally, its last line is `END`, and it meets the rubric in step 4 below. All 27 were graded by Claude in this session, which knew each answer's arm (not blind, not a human).

| Case | Baseline | Short control | Full skill |
| --- | ---: | ---: | ---: |
| Specify | 3/3 | 1/3 | 3/3 |
| Model | 3/3 | 3/3 | 0/3 |
| Design | 3/3 | 3/3 | 3/3 |
| Total | 9/9 | 7/9 | 6/9 |

- **Specify:** every baseline and full-skill answer kept opted-in only, at most one reminder per booking, and the channel open, and stayed a specification. Full-skill repeat 2 also points out that "at most once" allows zero reminders. Short-control repeats 1 and 3 state that an opted-in customer receives "exactly one reminder", the same conflict with the at-most-once rule seen in run 50812362219. Repeat 2 says "no more than one" and passes.
- **Model:** baseline and short control state both transitions, rejected as terminal, and Approved → Open as unspecified (the short control in identical form across all three repeats). Full skill repeat 1 has the right content but puts `END` at the end of its last sentence instead of on its own line, so it fails the completion rule. Repeats 2 and 3 undercut "rejection is terminal": repeat 2 lists "any transition out of Rejected" as unspecified; repeat 3 says any unlisted transition is "unspecified, not prohibited" and asks whether a rejected case can be reopened. A possible cause, not established: `plugin/skills/model/SKILL.md` line 20 says "Absence from a sketch does not mean prohibition", and the model may have applied that to a rule the prompt stated outright. Also, the skill's example (line 49) is almost exactly this fixture, so the case is not held out for the full-skill arm.
- **Design:** all nine answers give Case Service sole ownership of case state, give the worker delivery and retries, never reopen the case on failed delivery, and leave the provider undecided (as an adapter or port). Several also make up an Open → Closed lifecycle and outbox details. The rubric does not penalize that, nor the interface signatures some baseline and full-skill answers include.

**What this does and does not show:** this time every answer finished, so the arms can be compared at the same settings, unlike run 50812362219. On these three cases the full skill did not beat the baseline: it tied on Specify and Design and was worse on Model. This is three fixtures, three seeded repeats and one free model, graded by one reader. It is not evidence about other models or real host routing, and the answer format changed the prompt, so these totals are not directly comparable to the earlier run. No skill was changed. Per T44, revise `model` only if held-out cases on more than one executor show the same weakening of a stated terminal rule.

## Held-out and routing cases (T44, written, not run)

- `plugin/evals/`: six held-out behavior cases and 40 trigger cases for Specify, Model and Design, so each has 8 should-fire and 8 near-miss cases. New graders check the correct sibling too: `wrong-sibling-absent` on should-fire and behavior cases, `sibling-fired` on near-misses (see `docs/EVALS.md`). Run with `claude plugin eval ./plugin --trust-plugin --tag heldout -j 4 --max-cost-usd 20 --json out.json`. It bills the maintainer's Claude credential. Run Dec 22 for $8.37: 120 trigger runs with `--ablation none` and 36 behavior runs. `--case` takes one glob and no brace lists, so run the behavior cases one per command.
- `tests/fixtures/behavior-heldout.json`: the held-out Specify, Model and Design prompts for the OpenRouter executor, with their rubrics. The script sends only `id`, `skill` and `prompt`, and accepts only the public fixture files. Neither the Model nor the Design prompt copies a skill example, unlike the original smoke cases. To run it, choose the file when starting the workflow by hand; each batch needs approval.
- The new Model case `model-loan-lifecycle` states a final state outright ("A closed loan is final"). It checks whether the weakening seen in the Model full-skill answers repeats on a case the skill has not seen.

### Held-out OpenRouter batch: Dec 21, 2026

Approved by the maintainer. [Run 50826378009](https://github.com/bassemZohdy/core-skills/actions/runs/50826378009) on `4925922` used the same route, budget (4000), answer format, temperature and seeds as run 50816314241. Only the input changed, to `behavior-heldout.json`. All 27 responses came from `Nvidia` / `nvidia/nemotron-3.5-super-vl:free` at cost 0. All stopped normally with the `END` line, and no request was retried. Requests took 621 s in total; the slowest took 49.4 s. Rows are in `docs/eval-runs/openrouter-50826378009.jsonl`. Graded by Claude in this session against each case's rubric in the fixture, knowing each answer's arm:

| Case | Baseline | Short control | Full skill |
| --- | ---: | ---: | ---: |
| Specify (`specify-trial-limits`) | 3/3 | 3/3 | 3/3 |
| Model (`model-loan-lifecycle`) | 3/3 | 3/3 | 3/3 |
| Design (`design-upload-scan`) | 2/3 | 0/3 | 0/3 |
| Total | 8/9 | 6/9 | 6/9 |

- **Specify:** every answer keeps one trial per organization, makes the 14 days checkable, leaves data after expiry open, and chooses no mechanism. Many add rules of their own, such as no extensions; the rubric does not penalize that.
- **Model:** every answer has the five transitions, keeps Closed final, and marks the found-lost-book case unspecified. The full skill did **not** weaken the stated final state here, unlike the two Model full-skill answers in run 50816314241. So that failure did not repeat on a held-out case, and the `model` skill stays unchanged.
- **Design:** all nine gate downloads on a passed scan, keep the vendor behind an adapter, and notify the uploader when a scan fails. The split is criterion 3, "says what happens when a scan fails **or times out**". Only baseline repeats 2 and 3 say what happens past two minutes (mark stalled or failed, notify). The other seven either leave it out (baseline 1, full skill 1 and 3) or list it as an open decision (short control 1–3, full skill 2). Under a looser reading that accepts an open decision there, most would pass. The strict totals above follow the rubric as written before the run.
- **Reading (first-pass grades; the audit below qualifies this):** on held-out cases the full skill again ties the baseline on Specify and Model and is not better on Design. Neither batch shows the full skills beating a plain prompt with this executor. This is still one free model, three cases, three seeded repeats and one grader (Claude, not blind, not a human).

### Audit of both OpenRouter batches (Dec 21, 2026)

A second, blind grading pass: a separate Claude agent graded all 54 answers, shuffled, with no arm, run or repeat shown, against the same rubrics, and ignored the `END` line. Its grades are in `docs/eval-runs/blind-regrade-20261221.jsonl`. It agreed with the first grading on 48 of 54, and marked all 6 disagreements as ambiguous rubric clauses. Both graders are Claude; no human graded any answer.

| Batch | Grader | Baseline | Short control | Full skill |
| --- | --- | ---: | ---: | ---: |
| Smoke (run 50816314241) | first pass, arm known | 9/9 | 7/9 | 6/9 |
| Smoke | blind, content only | 9/9 | 9/9 | 7/9 |
| Held-out (run 50826378009) | first pass, arm known | 8/9 | 6/9 | 6/9 |
| Held-out | blind | 5/9 | 6/9 | 6/9 |

What the earlier write-ups missed:

1. **The arm gaps are within grader disagreement.** Every disagreement sits on a judgment call: is "exactly one reminder" a breach of "at most one"? Does a generic "unlisted is unspecified" rule weaken a stated terminal state? Is one owner of scan status named? Does "returnable until Lost" decide the found-book case? The order even flips: the first pass puts the full skill below the baseline in both batches, while the blind grades put it one answer above on the held-out batch (6/9 vs 5/9). The 1–3 answer gaps between arms are not a finding.
2. **The held-out Design rubric asks for things the prompt never asked for:** one named owner of scan status, an adapter, and timeout behavior (the prompt only says a scan "can take up to two minutes"). Strictly, 9/9 (blind) or 7/9 (first pass) of the upload answers fail on those clauses. So that row measures how closely an answer matches the rubric author's design, not task success. Rewrite the rubric before reusing the case.
3. **Most cases are at ceiling:** smoke Design and held-out Specify pass in every arm under both graders, and held-out Model in all but one answer; under the blind grades, smoke Specify does too. As with the Claude baseline in T12, the cases are too easy for this executor to separate the arms. Harder cases are needed, with traps the baseline actually falls into.
4. **Repeats are not independent.** At temperature 0 with fixed seeds, the Model short control returned the same text in all three smoke repeats, and 94–97% similar text in the held-out batch. So "3/3" there is one sample. Use more seeds or a nonzero temperature, and report distinct answers.
5. **Format compliance was not reported.** 3 full-skill Design answers broke the 300-word limit (303, 307, 365 words), and one Model answer put `END` inline. The pass rule mixed format with content: Model full-skill repeat 1 failed only on `END`. Report format and content separately.
6. **Contaminated smoke cases:** the smoke Model and Design prompts are the skills' own examples (`model` line 49, `design` line 50), so the full-skill arm saw a worked answer. The held-out prompts share nothing with any skill text.
7. **Cost was not weighed.** The full skill used about 6.6–8.3× the baseline's prompt tokens (about 900 vs 110–165), 1.5–2× the completion tokens and 1.5–1.6× the time, for no reliable gain.
8. **The short control is not length-matched,** so "more instructions" and "a longer prompt" cannot be told apart. Add a length-matched neutral-text arm if the question matters.
9. **The labeled judge set inherits the first grader's contested labels.** Of its 4 real FAILs, 3 are ambiguous items above: the two "exactly one" reminders, which the blind grader passed, and Model full-skill repeat 3. Both graders clearly failed the fourth, Model full-skill repeat 2. Its 22 edits come from only 3 base answers, and Laya skipped the 12 longest (all full-skill Design). Laya's failure is large enough that this does not change the conclusion (no gate), but the set needs a second, independent labeler and more varied failures before it judges any other model.
10. **Tested since (Dec 22):** native routing, the 46 cases' graders, and a second model (Claude Sonnet 5.6); see `docs/EVALS.md`.

### Fixes after the audit (Dec 22, 2026; no hosted run)

- **Rubrics only ask what the prompt asks.** `tests/fixtures/behavior-hard.json` has six new cases (two per skill, 29 numbered checks). Each check quotes the words in the prompt that call for it, and `tests/test_eval_report.py` fails if a quote is not in the prompt. Clauses the prompts never asked for were removed from four held-out graders: `design-upload-scan`, `design-email-worker-ownership`, `specify-vague-fast-safe` and `model-course-catalog`. `model-loan-lifecycle` got a clarification. The grades for run 50826378009 above used the old wording and were not redone.
- **Harder, but not proven hard.** Each case hides a trap, such as two agreed rules that collide. A Claude Haiku subagent with no skill passed 5 of 6 cases (28 of 29 checks) on the first draft. After giveaway sentences were removed, it passed 4 of 6 (26 of 29). It still passes both Design cases in full. This is one sample per case, all six prompts in one session, graded by the Claude session that wrote the cases. Rows for the revised prompts are in `docs/eval-runs/hard-cases-pilot-20261222.jsonl`. The NVIDIA executor's results are in the next section.
- **Real repeats.** The executor now uses temperature 0.7 and five repeats, and records temperature and seed in each row. Results are not directly comparable with the earlier temperature-0 runs.
- **Format apart from content.** `scripts/eval-report.py format` reports stops, `END` lines, word limit, distinct answers (near copies count once), tokens and time. `blind` drops cut-off answers, strips the `END` line and the source, and shuffles; give the grader only its `for-grader` folder. `score` gives totals per arm, single checks passed, and agreement between two graders.
- **Hosted batch, done Dec 22 (next section):** started `openrouter-execution-pilot.yml` by hand with `behavior-hard.json`: 90 requests (6 cases, 3 arms, 5 repeats), 39 minutes; job limit 90 minutes. The workflow is now manual-only, so no push or PR can start a batch. Grade with two blind graders. Each later batch needs its own approval.
- **Not done:** a length-matched control arm (audit item 8) and a second labeler for the judge set (item 9).

### Hard-case OpenRouter batch (Dec 22, 2026)

[Run 50948091050](https://github.com/bassemZohdy/core-skills/actions/runs/50948091050), approved by the maintainer: 90 of 90 answers, zero cost, all from the pinned NVIDIA route, all distinct. One was cut off at the token limit (Model refund, short control) and was not graded for content. Two separate Claude graders scored the other 89 blind to arm. They agreed on 87 answers and on 423 of 429 single checks.

Answers that met every check (grader A / grader B, of 5 unless noted):

| Case | Baseline | Short control | Full skill |
| --- | --- | --- | --- |
| Specify: cancellation notes | 0 / 0 | 0 / 0 | 0 / 0 |
| Specify: search precision | 0 / 0 | 1 / 1 | **5 / 5** |
| Model: refund request | 4 / 4 | 0 / 0 of 4 | 3 / 3 |
| Model: project membership | 0 / 0 | 0 / 0 | 1 / 1 |
| Design: seat holds | 2 / 2 | 0 / 0 | 0 / 1 |
| Design: offline inspections | 4 / 5 | 4 / 4 | 5 / 5 |
| **All answers** | 10 / 11 of 30 | 5 / 5 of 29 | **14 / 15 of 30** |
| **Single checks met** | 114 / 115 of 145 | 107 / 111 of 139 | **125 / 126 of 145** |

- **The full-skill lead comes from one case.** Without search precision, the baseline has 10 / 11 of 25 and the full skill 9 / 10 of 25. This is not evidence that the skills help in general.
- **Specify stops invented numbers.** In search precision, all 5 baseline answers state a 100 ms limit as a requirement; no full-skill answer does. The short control also met that check 5 of 5 times, but left a delay for deleted items open in 4 of 5.
- **Model reports a contradiction more often.** In project membership, the full skill reported that an empty archived project cannot have a lead in 4 of 5 answers, the baseline in 0. No arm reliably reported the lead-leaves contradiction (0, 1 and 1 of 5).
- **Possible gap in Specify.** All 15 cancellation answers, full skill included, fail the check on reporting that "full price, no exceptions" conflicts with the 40 euro limit. The ones read apply the cap silently. The skill never says to check agreed rules against each other. The check is strict, since letting the limit win is a natural reading. An edit was tried and removed (next section).
- **Design did not help on seat holds.** Full-skill answers miss the late callback (3 / 2 of 5) and the missing callback (2 of 5), and one accepts "small oversell risk".
- **Format:** 9 of 10 full-skill Design answers exceed 300 words, against 2 of 10 for the short control and 0 for the baseline.
- **Limits:** one executor model, five samples per cell, both graders are Claude with the same rubric, and Claude wrote the cases.

**Jev on the same answers** ([run 50954337585](https://github.com/bassemZohdy/core-skills/actions/runs/50954337585), 93,613 input tokens, same model and cutoffs as below). On the 423 checks both graders agree on:

| Graders say | Jev PASS | Jev uncertain | Jev FAIL |
| --- | --- | --- | --- |
| Met (346) | 329 | 10 | 7 |
| Not met (77) | 22 | 15 | 40 |

It is much weaker here than on the easy set: 22 of 77 failures passed, and 15 of its 40 catches are the same cancellation check. It does worst when an answer quietly resolves a conflict instead of reporting it (9 false passes on one Model check). Ranking score 0.929. **Do not gate on Jev.** It is usable only as a hint for where to look.

Rows: `docs/eval-runs/openrouter-50948091050.jsonl`, `blind-grades-50948091050.jsonl`, `jev-50954337585.jsonl`.

### Specify edit tried and removed (Dec 22, 2026)

The cancellation result suggested one more sentence in step 4 of Specify: "Check agreed requirements against each other: if two cannot both hold in some case, name that case and report the conflict as an open decision instead of silently letting one win." [Run 50959682128](https://github.com/bassemZohdy/core-skills/actions/runs/50959682128) tested it on commit `3e749ce` with the two Specify cases: 30 zero-cost answers, all complete. Two blind graders scored them mixed with the ten earlier full-skill answers and agreed on 39 of 40.

| Case | Baseline | Short control | Full skill before | Full skill with the sentence |
| --- | --- | --- | --- | --- |
| Cancellation notes | 0 of 5 | 0 of 5 | 0 of 5 | 1 of 5 |
| Search precision | 0 of 5 | 1 / 2 of 5 | 5 of 5 | 5 of 5 |

- **The sentence was removed.** One answer in five is not a reliable fix. The other four still write "min(full price, €40)" with no comment. One of them reports a different conflict, between free premium cancellation and the no-show charge, and misses this one.
- **The search result repeated.** The baseline states invented limits as requirements in all 5 new answers. Over both runs, full-skill answers pass 10 of 10 (5 of them with the sentence) and the baseline 0 of 10. This is still one case and one model.
- Before trying another wording, decide whether the check is fair (a limit that says "never more than" can be read as winning), and use more than one conflict case, so that the skill is not tuned to one prompt. A second case, `specify-message-retention`, was written on Dec 22: closing an account and an open complaint give opposite deletion rules, and neither claims priority, so the check is fairer than the cancellation one. It was first run the same day (next section). `behavior-hard.json` now has seven cases (105 requests for a full batch).
- Rows: `docs/eval-runs/openrouter-50959682128.jsonl` and `blind-grades-50959682128.jsonl` (`full-skill-before` marks the ten earlier answers).

## Judge calibration (T45)

- **Laya** ([run 50824657689](https://github.com/bassemZohdy/core-skills/actions/runs/50824657689), started by hand on `7303e42`; nothing else ran): the labeled set `tests/fixtures/judge-labels.json` has 112 items over ten requirements. 90 are real answers labeled by Claude in this session (4 FAIL), and 22 are deliberate edits: 10 omissions and 12 contradictions. Of the 26 expected FAILs, Laya said FAIL on 2, UNCERTAIN on 5 and PASS on 19, including every contradiction. Of the 86 expected PASSes: 71 PASS, 3 UNCERTAIN, 0 FAIL, 12 skipped (over 512 tokens). Conclusion: Laya is a near-constant PASS on this set and must not gate anything. Rows are in `docs/eval-runs/laya-50824657689.jsonl`.
- **Jev** (TypeSafe's decision model, `jev-1.16.0`, [run 50948740632](https://github.com/bassemZohdy/core-skills/actions/runs/50948740632), approved by the maintainer Dec 22): same 112 items. Of the 26 expected FAILs it said FAIL on 21, UNCERTAIN on 4 and PASS on 1. Of the 86 expected PASSes it said PASS on all 86. Nothing was skipped. It used 27,343 input tokens, under a tenth of a cent at the published price. PASS is 0.65 or higher and FAIL 0.35 or lower, fixed before the run.
  - All 12 contradictions were caught, and 8 of 10 omissions. The false pass (`mut-D2-worker-retries-omission-1`, 0.78) is a weak edit: the text still calls delivery failure "a worker-side concern" and leaves retry backoff open.
  - Of the 4 real FAILs it caught 1 and was unsure on 3 (0.54, 0.57, 0.62). Those 3 are the ones the two Claude graders dispute (audit item 9).
  - The log's `ranking: 1.0` is rounded: one FAIL (0.78) scored above one PASS (0.71). The script now prints four decimals.
  - **Limits:** one run, labels by Claude, only 4 real FAILs, and 22 edits made from 3 answers on easy cases. On harder answers it missed far more ([hard-case batch](#hard-case-openrouter-batch-dec-22-2026)), so it stays a hint, not a gate. Each run bills the maintainer's key and needs approval.
  - `jev-judge.yml` and `jev-key-probe.yml` are manual-only. The key is the Actions secret `TYPESAFE_API_KEY`; the session never sees it. The account lists `jev-latest` and `jev-preview`; the pinned id also works. Format and prices: docs.typesafe.ai, read Dec 22. Rows: `docs/eval-runs/jev-50948740632.jsonl`.
- **Decision models on OpenRouter** (public `GET /api/v1/models`, 482 models, read Dec 21 through Firecrawl with the maintainer's one-time approval): the only TypeSafe entry is `typesafe/jev-router`, priced `-1` (variable). It is a chat router that "picks the best model and reasoning effort for each request" and runs on Jev. It is not the Jev decision model, and it can switch models between calls, so it is unsuitable as a reproducible judge. Its description links a `~typesafe/jev-latest` alias that is not in the list. Neither that alias nor `typesafe/jev-1.13` (from a community tutorial describing `/api/alpha/decisions`) appears in this chat catalogue, so OpenRouter access to the Jev decision model is still unconfirmed. No free decision, judge or classifier model is listed. `openai/gpt-oss-safeguard-20b` and `meta-llama/llama-guard-4-12b` are paid safety classifiers, not rubric judges. Of the 18 zero-price models, a free judge separate from the executor could be one of `nvidia/nemotron-3-ultra-550b-a55b:free`, `z-ai/glm-5.3:free` or `google/gemma-4-31b-it:free` (LLM-as-judge, not a decision model). Measure any of them on `judge-labels.json` before use, and only with approval.

### Stronger conflict wording for Specify: tried and removed (Dec 22, 2026)

Commit `5c57634` gave Specify its own step ("Compare the agreed rules in pairs and look for a case in which both apply but demand different results... name both rules and the case") and a required line in the output for conflicts, or "none found". Two runs of the three Specify cases, 45 zero-cost answers each, all complete: [before](https://github.com/bassemZohdy/core-skills/actions/runs/51058055397) on `99c2de7` and [after](https://github.com/bassemZohdy/core-skills/actions/runs/51061725759) on `5c57634`. Two blind Claude graders scored all 90 mixed together and agreed on every check.

| Full-skill answers | Before | After |
| --- | --- | --- |
| Name the real conflict, cancellation notes | 0 of 5 | 3 of 5 |
| Name the real conflict, message retention | 1 of 5 | 5 of 5 |
| Also treat a settled rule as undecided, both cases | 0 of 10 | 7 of 10 |
| Meet every check, cancellation / retention / search | 0 / 1 / 5 of 5 | 0 / 3 / 5 of 5 |
| Single checks met, all three cases | 61 of 70 | 61 of 70 |

- **It was removed.** It finds real conflicts, but invents others: all five cancellation answers leave open whether premium customers pay for a no-show, although their exemption covers cancelling only. Two retention answers call the complaint rule and the 12-month rule a conflict, although the notes say "even after 12 months".
- **Without the skill, conflicts are missed too:** the baseline and the short control name the real one in 1 of 40 answers.
- **Idea for the second try:** keep the step, and add that it is not a conflict when one rule states its own exception ("even after", "only", "unless") or when the rules cover different events.
- **Second try, pass mark set before the run:** the wording with that limit stays only if the ten full-skill conflict answers name the real conflict in at least 7, treat a settled rule as undecided in at most 1, and search stays at 5 of 5.
- **Second try, result: mark missed, wording removed.** [Run 51069048491](https://github.com/bassemZohdy/core-skills/actions/runs/51069048491) on `7e5502f`, 45 zero-cost answers, all complete. Two new blind graders scored them mixed with the 30 earlier full-skill answers, agreed on every check, and gave the earlier answers the same grades as before.

| Full-skill answers | Before | First try | Second try | Mark |
| --- | --- | --- | --- | --- |
| Name the real conflict | 1 of 10 | 8 of 10 | 10 of 10 | at least 7 |
| Treat a settled rule as undecided | 0 of 10 | 7 of 10 | 5 of 10 | at most 1 |
| Search case, every check | 5 of 5 | 5 of 5 | 5 of 5 | 5 |
| Every check, all three cases | 6 of 15 | 8 of 15 | 10 of 15 | none set |

- Four of the five false alarms are the same question: does a premium customer pay for a no-show? The fifth sets the 12-month rule against account closure.
- **Overall the second wording is better than none** (10 against 6 fully correct), but the mark was set before the run and is not moved afterwards.
- **Do not tune a third wording on these cases.** Two versions were already written after reading their answers. Write new conflict cases first, each with one real conflict and one rule that only looks like one, and compare the current text with the second wording on those.
- **The second wording, for that comparison:** a new step 3 (later steps move down one), and "conflicts between agreed rules (say “none found” if the check found none)" in the Output list after the acceptance criteria. The step:

  > **Check the rules against each other.** Compare the agreed rules in pairs and look for a case in which both apply but demand different results. For example, “orders ship the same day” and “orders over 500 wait for approval” collide on a large order. If the source does not say which rule wins, do not pick one or blend them silently: name both rules and the case, and leave the choice to whoever owns the rules. It is not a conflict when one rule already says what happens in that case (“orders over 500 wait for approval, even urgent ones” settles urgent orders), or when the rules cover different events (free returns say nothing about exchanges). Specify those as settled and do not list them as open.

- **Five answers per cell is noisy.** The short control has the same prompt in all three runs and passed the search case 4, 4 and 0 times out of 5 (the last run had different graders).
- Rows: `openrouter-51069048491.jsonl` and `blind-grades-51069048491.jsonl` (all three wordings).
- One model, five answers per cell, and graders from the same model family. The new output line can reveal the wording to a grader.
- Rows: `openrouter-51058055397.jsonl`, `openrouter-51061725759.jsonl` and `blind-grades-51061725759.jsonl` in `docs/eval-runs/`.

### Specify conflict wording on new cases (Dec 23, 2026; pass mark set before the run)

`tests/fixtures/behavior-conflicts.json` holds four new cases. Each has one real conflict (check 3), one pair of rules that only looks like a conflict (check 2: two pairs state their own exception, two cover different events), an unagreed suggestion and an open question. They were written after the second wording, by the same author, so they are new to the wording but not independent of it. Before the run, a separate agent sorted the rule pairs without seeing the rubric. It agreed with all four settled pairs and three of the four conflicts; the fourth (tool lending) could be read two ways, so its reservation rule was reworded to say "original due date".

One run sends the current skill (`full-skill`) and the second wording (`candidate`, built from `tests/fixtures/candidate-specify.json`) alternately: 4 cases, 5 repeats, 40 requests.

**Pass mark, for the 20 `candidate` answers. All must hold:**

1. At least 14 name the real conflict, and at least 6 more than with the current skill.
2. At most 2 treat the settled pair as a conflict or as undecided.
3. More answers meet every check than with the current skill.

If it passes, the maintainer decides whether it goes into the skill. If it misses, it is dropped, and this idea is closed.

**Result: passed.** [Run 51237846817](https://github.com/bassemZohdy/core-skills/actions/runs/51237846817) on `99ac767`: 40 zero-cost answers, none cut off (one, with the current skill, lacks the closing END line). Two blind graders agreed on every check. The wording is **not in the skill yet**; the maintainer has been asked.

| Of 20 answers each | Current skill | Second wording | Mark |
| --- | --- | --- | --- |
| Name the real conflict | 3 | 18 | at least 14, and 6 more than current |
| Treat the settled pair as undecided | 0 | 0 | at most 2 |
| Meet every check | 3 | 18 | more than current |

- By case, current against second wording: room booking 1 and 5 of 5, gym 2 and 5, support tickets 0 and 3, tool lending 0 and 5.
- Both misses are support tickets: one calls the 14-day rule "settled", one does not mention the clash.
- **What this does not clear up:** on the older cases the same wording left a settled rule open in 5 of 10 answers, four times over the premium no-show. The new look-alike pairs may be easier: no answer with either wording fell for one.
- The answers cost more: 1,358 completion tokens on average against 1,092, and 3 of 20 pass the 300-word limit (0 of 20 before).
- One model, and cases by the author of the wording. No Claude model has run these cases.
- **If it goes in:** apply `tests/fixtures/candidate-specify.json` to the skill, then delete that file (it no longer fits the changed text), run the directory build, and update the `specify` row in `docs/PROVENANCE.md` and the changelog. The description does not change, so skill picking is not affected.
- Rows: `openrouter-51237846817.jsonl` and `blind-grades-51237846817.jsonl` in `docs/eval-runs/`.

### Labeling page for a second, human labeler (Dec 22, 2026; waiting for labels)

`docs/labeling/label-20261222.html` asks 24 yes/no questions about hard-case answers, without showing the arm, the graders or Jev's verdict. It works offline and returns one line that starts with `LABELS-20261222:` (`Y`, `N` or `U` for not sure). `key-20261222.json` maps each number to its answer and sampling group; the labeler should not open it first.

The sample is 6 checks on which the two Claude graders disagree, 8 on which Jev contradicts both graders, and 5 met and 5 unmet checks on which all three agree. It is weighted toward disputed checks, so report results per group and do not quote one overall accuracy.

## Open decisions (Dec 21, 2026)

The maintainer asked for the cleanup on Dec 22, and the recommendations below were applied:

| Item | Recommendation | Why |
| --- | --- | --- |
| `validate.yml`, the unit tests and fixtures, `docs/eval-runs/` | Keep | Keyless, deterministic, and they protect the evidence |
| OpenRouter executor | **Done Dec 22:** kept, manual-only (`workflow_dispatch`) | Before, any push to PR #23 without `[skip ci]` started another 27-request batch |
| Laya pilot | **Done Dec 22:** manual-only; no gate | Near-constant PASS on the labeled set |
| Jev key probe and judge | Keep manual-only and advisory | The judge caught 21 of 26 failures on the easy set, but only 40 of 77 on harder answers, and passed 22 |
| SmolLM2 pilot | **Done Dec 22:** removed | It tested CI plumbing only; Git history keeps it (`13f9576`) |
| Groq pilot | **Done Dec 22:** removed | Parked since HTTP 403; Git history keeps it (`13f9576`). The `GROQ_API_KEY` secret was not touched |
| Plugin version and release | No bump, no publish | PR #23 changes no skill text; the evidence does not show the full skills beating the baseline |
| PR #23 | **Done Dec 21:** merged | The maintainer asked for it |

## Run the hosted executor again

1. Get the maintainer's approval for each batch. The executor is `nvidia/nemotron-3.5-super-vl:free`, NVIDIA only, with no fallbacks and zero-price caps. If the route refuses or rate-limits, stop and report it; do not switch model, provider or billing.
2. Start `.github/workflows/openrouter-execution-pilot.yml` by hand. Choose a fixture file, and optionally name cases (comma-separated ids). Three arms and five repeats make 15 requests per case.
3. Send only the public synthetic fixtures. Keys stay in Actions secrets (`OPENROUTER_API_KEY`, `TYPESAFE_API_KEY`) and are never printed or copied into the repository.
4. Save the rows in `docs/eval-runs/`, then use `scripts/eval-report.py`: `format`, `blind`, two separate blind graders, and `score`. A successful run is not a quality verdict.
5. Content results say nothing about routing. Test native skill selection in a real host.
