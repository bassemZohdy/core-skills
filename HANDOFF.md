# Handoff

Updated 2026-12-26. Open work is in [TODO.md](TODO.md), results are in [docs/EVALS.md](docs/EVALS.md). The run-by-run notes that used to be here are in [the version of Dec 23](https://github.com/bassemZohdy/core-skills/blob/dfeb8ee/HANDOFF.md).

## State

- Eleven skills, plugin `reasoning-skills`, version `0.1.4`, everything on `main`.
- `0.1.3` (Dec 24) brings Specify's check for agreed rules that conflict. It is published on GitHub as `v0.1.3` (Dec 25) and also covers `0.1.2`, which had no tag. The maintainer does this by hand: a Claude cloud session gets HTTP 403 when it creates a tag or a release, or deletes a branch.
- `0.1.4` (Dec 25) brings Model's step for rules that cannot last (T50). It has no tag and no GitHub release: the maintainer decided to skip them (Dec 25). Plugin updates come from `main` and do not need them. The next release text should cover `0.1.4` too.
- T45 is closed without labels from a person (Dec 24): **no person has checked Claude's grading**, and both automatic judges stay advisory. To take it up again, someone other than Claude answers the 24 questions in `docs/labeling/label-20261222.html`. Then run `python scripts/eval-report.py labels "LABELS-20261222: 1Y 2N ..."` and restate the judge results in `docs/EVALS.md`. The maintainer has a private copy of the labeling page on claude.ai, "Label the test answers", which saves every tap: read its database collection `labels-20261222` (documents `q01` to `q24`, field `answer`: Y, N or U).
- The maintainer's priority (Dec 22): make progress, keep everything pushed, leave release work for last. The two open tasks, T53 and T54 in `TODO.md`, need the maintainer; nothing is urgent.
- `ai-skills` is archived since Dec 26. Its other skills live in [`open-workflow-skills`](https://github.com/bassemZohdy/open-workflow-skills) and [`sandbox-skills`](https://github.com/bassemZohdy/sandbox-skills), each with its own `TODO.md`. `critical-doc-review` is retired in favor of Review.

## Rules

- **Ask before any hosted or billed run,** each time. This covers OpenRouter, Jev, Laya, `claude plugin eval` and `scripts/claude-execution-pilot.py`. All these workflows are manual-only.
- **OpenRouter:** only `nvidia/nemotron-3.5-super-vl:free`, NVIDIA only, no fallback, zero-price caps. If it refuses or rate-limits, stop and report; do not switch model, provider or billing.
- **Send only the public synthetic fixtures.** Keys stay in Actions secrets (`OPENROUTER_API_KEY`, `TYPESAFE_API_KEY`). Never print them, copy them into the repository or ask for them in chat. Leave the unused `GROQ_API_KEY` secret alone.
- **Keep three questions apart:** what a skill makes the model write, whether a grader judges it correctly, and whether the host loads the right skill. Passing CI answers none of them.

## Test a skill change on the free model

1. Write the cases first, in a fixture under `tests/fixtures/`. Every check quotes the words of the prompt that ask for it. Set the pass mark before the run and write it down.
2. To compare a trial wording with the current skill, add `tests/fixtures/candidate-<skill>.json` with `{"replace": [["old text", "new text"]]}`. Delete it when the text goes into the skill.
3. Start `openrouter-execution-pilot.yml` by hand: choose the fixture, and optionally case ids and arms (`full-skill,candidate`). Each case takes 5 requests per arm, and a request takes half a minute to a minute. Run the current skill on older cases again too, so both sides are from the same day: the same skill passed one check of the refund case in 4 or 5 of 5 answers on Dec 22 and in 2 of 5 on Dec 25. Start a third run only when the first has finished: the workflow keeps just one waiting.
4. Save the rows in `docs/eval-runs/`. Run `scripts/eval-report.py` with `format`, then `blind`, give two separate graders only the `for-grader` folder, then `score`.
5. Do not tune a wording on cases whose answers you have read. Test it on new ones.
6. Start a trial only from a failure that shows up in more than one case. The Design trial (T49) came from a single case, and the new cases turned out too easy to decide anything.

## Known weak spots

- On two older cases, Specify's new step left a settled rule open in 5 of 10 answers. On four new cases it did so in none of 20.
- Model's new step names 13 of 15 clashes on three new cases (2 of 15 before) and 18 of 20 on four older ones (8 of 20 before). In `model-studio-session` three of five answers still leave out an allowed transition, and in `model-repair-request` two of five report a clash that the rules settle. All of this is on the free model.
- On Claude (Dec 26) neither step shows a gain, because Claude names the conflicts without them. With Model's step, all three answers on `model-repair-request` report the settled clash ([numbers](docs/EVALS.md#results-on-claude-code)). Whether the step stays is the maintainer's decision; Claude recommends keeping it.
- Design answers run past a 300-word limit in 16 of 35 cases (Dec 24), 10 of them by 30 words or fewer. In `design-seat-holds` some leave out what happens after a late callback, or the check that stops two customers at once. A wording against this was tested and dropped on Dec 24.
- `trigger-analyze-yes-5` loads Analyze in about half the runs.
- Jev is a usable first check for Specify answers, but not for Model or Design ([numbers](docs/EVALS.md#judges)).
- All graders so far are Claude, Claude wrote the cases, and no person has checked either.
