# Core Skills evaluation handoff

Updated 2026-12-21. The action list is in [TODO.md](TODO.md#p1--core-skills-behavior-evaluation-2026-12-21). The evaluation design and commands are in [docs/EVALS.md](docs/EVALS.md).

## Where to resume

- Repository: `bassemZohdy/core-skills`. [PR #22](https://github.com/bassemZohdy/core-skills/pull/22) merged the eleven skills and harness documentation on `main` (merge `cba683826e269454e520216c0ba4496298abeccf`). No marketplace release was made; plugin version remains `0.1.1`.
- [Draft PR #23](https://github.com/bassemZohdy/core-skills/pull/23), branch `test/keyless-skill-rubrics`, holds the pilot. Do not treat that branch as released or merge it unasked. Check its latest head and run status before making changes.
- Keep three questions separate: **content execution** (generate an output), **grading** (check output against criteria), and **routing** (which skill the host loads). Explicitly including a skill in the input does not test native routing. CI green is not a quality verdict.

## Evidence already collected

| Evidence | What it establishes |
| --- | --- |
| [Keyless validation](https://github.com/bassemZohdy/core-skills/actions/runs/50803693778) | The package checker and 38 unit tests passed. The grader unit tests use fixtures, not fresh model outputs. |
| [SmolLM2 controls](https://github.com/bassemZohdy/core-skills/actions/runs/50808165729) | Same three synthetic tasks, baseline/short/full arms and 220-token budget. Eight of nine ran into the cap; concise Specify preserved the facts, while concise Model and Design still failed. SmolLM2 is useful for testing CI plumbing, not for judging skill quality. No skill was changed based on this. |
| [Laya INT4 advisory run](https://github.com/bassemZohdy/core-skills/actions/runs/50806266371) | Verified cache reuse, no inference API key, about half a second per two-order check. Binary: 2/5 correct, 3 false passes. Four-way: 1/5 correct, 4 abstentions, 0 false passes. Five variants of one criterion only. Not a merge gate. |
| [Groq diagnostic](https://github.com/bassemZohdy/core-skills/actions/runs/50811145360) | Secret was available to the job, but GPT-OSS 120B, models list and Qwen probe all returned 403; cause unclassified, zero comparison outputs. Groq workflow is parked behind `CORE_SKILLS_ENABLE_GROQ == 'true'`. |
| [OpenRouter run](https://github.com/bassemZohdy/core-skills/actions/runs/50812362219) | 27/27 responses returned through the pinned free endpoint; 15 truncated. See scored results below. Code under test: `d544d5aed043d59572435d7d8ea5b683e0af4a1c`. |

### OpenRouter outcome: Dec 21, 2026

The [job](https://github.com/bassemZohdy/core-skills/actions/runs/50812362219/job/156813465828) returned all 27 API responses from `Nvidia` on `nvidia/nemotron-3.5-super-vl:free`, with reported cost $0 each. Fifteen hit the output limit (`finish_reason: length`), including six with no final text. A pass below requires the response to stop normally and meet the independent content criteria; budget-truncated runs are not quality verdicts. Manual grading:

| Case | Baseline | Short control | Full skill |
| --- | ---: | ---: | ---: |
| Specify | 3/3 | 0/3 | 0/3 |
| Model | 3/3 | 2/3 | 0/3 |
| Design | 0/3 | 3/3 | 0/3 |
| Total complete passes | 6/9 | 5/9 | 0/9 |

- Specify baseline preserved opt-in, at-most-once per booking, and the open channel in each completed answer. The only normally stopped short-control response introduced an unconditional exactly-one reminder on evaluation, conflicting with the at-most-once rule and its own later suppression rule. The other two short responses were budget-limited.
- Model baseline got both transitions, rejection as terminal, and approved reopening unspecified. Short repeats 1 and 3 did too. Full-skill output often got the core rules in the visible text but every response was cut off.
- Design passed all three short controls: clear state owner, notification retry owner, no automatic case reopen, and no chosen delivery provider. All Design baseline and full-skill responses were budget-limited.

No full-skill response finished normally, so don't claim the full skills reduce quality or select a winner from these pass totals. Before considering a new authorized batch, inspect an appropriate larger shared completion budget (which includes reasoning for this route) and a concise common answer contract, then compare at the same settings. Keep T43 open for that budget-controlled comparison. No additional run was dispatched.

### Prepared budget-controlled rerun (not dispatched)

Prepared on branch `claude/peaceful-hamilton-uegqke`, which has no PR, so the workflow cannot start from it. Nothing was sent to OpenRouter.

- **Budget:** `max_tokens` goes from 850 to 4000 for every arm. In run 50812362219 the normally stopped answers used 277–804 completion tokens for 20–214 visible words, so most of the budget went to hidden reasoning.
- **Shared answer contract**, placed after the arm text and before the task in all three arms: at most 300 words, no restating the task, last line `END`. It sets format only and carries no expected answer (offline test `tests/test_openrouter_pilot.py`).
- **Pass gate:** a response counts as finished only when `finish_reason` is `stop` *and* `end_marker` is true. The output rows now also record `max_tokens` and `prompt_tokens`.
- **Timeouts:** the earlier job took about 8 min 50 s against a 9-minute limit, and its slowest request took 43.9 s against a 45 s timeout. The request timeout is now 180 s and the job limit 45 min.
- **To run it** (needs the maintainer's go-ahead): bring these commits onto `test/keyless-skill-rubrics`. The path filter on PR #23 then starts exactly one 27-request job. Grade it with the same rubric as above.

## Resume the hosted executor

1. Read the OpenRouter run above and its job summary/logs first. Do not restart a good or still-running job. The proposed executor is `nvidia/nemotron-3.5-super-vl:free`, NVIDIA only, with fallbacks off and zero-price caps. The owner added `OPENROUTER_API_KEY` as a GitHub Actions secret. The credential was never read or copied into the repository. Leave the Groq secret alone unless the owner asks to change it.
2. Reproduce through `.github/workflows/openrouter-execution-pilot.yml` and `scripts/openrouter-execution-pilot.py`. The workflow is limited to same-repository PR #23 and checks out its stated head SHA. Avoid fork runs with credentials, `pull_request_target`, secret logs, private inputs, or sending any test artifacts beyond the authorized public synthetic data. The code logs answer text only, not model reasoning or credentials.
3. Compare three synthetic fixtures from `tests/fixtures/behavior-smoke.json`, with three repeats for each baseline/short-control/full-skill arm (27 API requests). Do not feed expected answers into the executor. Confirm the model/provider actually returned and the usage cost when available. Record any missing output, truncation, or unreported billing separately. If the free endpoint refuses or rate-limits, stop and report the exact blocker; don't change provider/model or use billing without approval.
4. Use the same human rubric across arms. **Specify:** only opted-in customers, at most one reminder per booking, channel remains undecided, and the answer is a specification rather than code. **Model:** open can become approved or rejected, rejected is terminal, and reopening approved is explicitly unspecified, not allowed or forbidden. **Design:** Case Service owns state; Notification Worker owns and retries notification delivery; failed delivery does not reopen a case; provider stays undecided. Keep visible evidence per result. Don't infer quality from the runner exit status, and don't count an echoed prompt as a completed design.
5. Only after finishing this first batch, add held-out cases and check skill routing in a real host. Keep Laya optional and separate. Do not claim a model is interchangeable with another; record exact routes/settings/seeds and account for output budgets, samples, and infrastructure errors.

When updating handoff text alone, avoid starting another 27-request job accidentally: GitHub PR path filters can still see earlier changed files on the open PR. If a doc-only commit uses `[skip ci]`, explicitly preserve the previous run SHA as the verified code result. Before any later merge, re-run the relevant checks on the actual final review commit with maintainer approval.
