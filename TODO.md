# TODO

Open work first, then a one-line record of what is done. The full task notes, with what was run and why, are in [the version of Dec 23, 2026](https://github.com/bassemZohdy/core-skills/blob/dfeb8ee/TODO.md). Results are in [docs/EVALS.md](docs/EVALS.md).

**Progress:** [█████████████████████████████░] 48/50 (96%) · P0 5/5 · P1 17/19 · P2 21/21 · P3 5/5

## P1 — Open

- [ ] **T45** Calibrate any semantic judge before gating.
  - Done: a labeled set of 112 items, and both judges measured on it ([results](docs/EVALS.md#judges)). Neither may gate anything.
  - Done Dec 23: the saved runs hold 230 real failures that both graders agree on (4 before), and `scripts/eval-report.py labels` turns a person's answers into the per-group comparison.
  - Done Dec 23: Jev measured on these runs. It passes 9 of 179 Specify failures but 16 of 35 Model failures, so it stays advisory.
  - Open, needs a person: the labels are Claude's alone. Someone else has to label `docs/labeling/label-20261222.html` (24 yes/no questions) and paste its `LABELS-20261222:` line to Claude.
  - Done when: the second labels are compared with the first, reported per sampling group, and the judge results are restated against them.

- [ ] **T49** Test a Design wording that follows every named failure to its end.
  - Why: in `design-seat-holds`, at most 1 of 5 answers written with the skill met every check, against 2 of 5 written without it. They name a mechanism and stop before saying what the customer ends up with. Of the 10 Design answers written with the skill, 9 passed the 300-word limit.
  - Ready Dec 24: five new cases in `tests/fixtures/behavior-design.json` (three with failures to follow, two simple ones where an extra part is the failure) and the trial wording in `tests/fixtures/candidate-design.json`.
  - Needs approval: 70 free requests. That is the five new cases, `design-seat-holds` and `design-offline-inspections`, with the current and the trial wording, 5 answers each, all on one day.
  - Pass mark, set before the run. Two graders work blind; an answer counts only if both say that it meets every check, and a cut-off answer does not count. Keep the wording only if all of these hold:
    - new failure cases: at least 10 of 15 answers count, and at least 5 more than with the current skill;
    - `design-seat-holds`: at least 3 of 5, and at least 2 more than with the current skill;
    - `design-offline-inspections`: at least 4 of 5;
    - simple cases: at most 2 of 10 answers miss check 1 (stays small), and at most 1 more than with the current skill;
    - length: no more answers over 300 words than with the current skill.
  - If 11 or more of the 15 already count with the current skill, the new cases are too easy to decide anything; report that instead.

## Later, not scheduled

- **Release `0.1.2`:** the version is on `main`, but there is no `v0.1.2` tag or GitHub release. Parked by the maintainer on Dec 22. The Specify rule-conflict check came after it and needs the next version number.
- **Specify on Claude:** the rule-conflict check has only been tested on one free model. A Claude run is billed and needs approval.
- **Model:** naming given rules that clash. Two wordings were dropped (T47, T48). A third try needs more cases like the refund one, where "any time" meets "final" and the text does not say which wins.
- **Analyze:** `trigger-analyze-yes-5` ("how does a B-tree index work") loads the skill in only about half the runs.
- **Store listings:** no answer is recorded from Cursor or Antigravity to the submissions of Nov 22.
- **`ai-skills`:** a pull request that removes its eight old copies and points to this repository (D1) is open since Dec 24. After it is merged, update the sentence in `docs/PROVENANCE.md` that says the upstream repository has not been changed.

## Decisions

| # | Decision |
| --- | --- |
| D1 | `core-skills` is the canonical home of these skills (Nov 11, 2026). |
| D2 | Superseded: the Claude manifest had no `version` until Dec 5, 2026. It is now pinned and equal to the Codex and Antigravity versions. |
| D3 | `define` is an on-demand skill with a real trigger, not an always-on guard. |
| D4 | Keep the generic skill names; the plugin namespace separates them. Collisions are described in `docs/INSTALL.md`. |
| D5 | First deferred, then done: submitted to the Claude directory and published there on Dec 15, 2026 as Reasoning Skills. |
| D6 | Hosted and billed runs are started by hand, each with the maintainer's approval (Dec 22, 2026). |

## P0 — Done: wrong or contradictory

- [x] **T01** Remove upstream residue from skill bodies.
- [x] **T02** Resolve the licensing contradiction.
- [x] **T03** Resolve the marketplace-status contradiction.
- [x] **T04** Decide the version policy before the first user installs.
- [x] **T05** Pin provenance.

## P1 — Done: triggering, evaluations and behavior

- [x] **T06** Rewrite all eight descriptions as triggers.
- [x] **T07** Remove the description overlaps.
- [x] **T08** Decide what `define` is.
- [x] **T09** Document name collisions with host built-ins.
- [x] **T10** Trim the "Relationships" sections to the nearest neighbors and make them consistent.
- [x] **T11** Add an eval suite with `claude plugin eval`.
- [x] **T12** Record the baseline and act on it.
- [x] **T13** Add trigger evals.
- [x] **T14** Smoke-test on Codex.
- [x] **T40** Add keyless grader and executor smoke tests.
- [x] **T41** Pilot a local decision-model judge.
- [x] **T42** Diagnose and park Groq access.
- [x] **T43** Finish and grade the hosted executor comparison.
- [x] **T44** Broaden and separate behavior from routing.
- [x] **T46** Decide what to keep and release.
- [x] **T47** Test a step that makes Model report given rules which cannot all hold. Dropped: it helped on new cases and harmed an older one ([result](docs/EVALS.md#model-and-rules-that-cannot-all-hold)).
- [x] **T48** Test a second wording for the same gap, with four lifecycle cases. Dropped: it missed two of five marks, one of them the same harm as T47 ([result](docs/EVALS.md#model-and-rules-that-cannot-all-hold)).

## P2 — Done: skill content, packaging, checker and CI

- [x] **T15** `plan`: ground it in the real starting state, allow writing the plan file, use a native plan mode.
- [x] **T16** `review`: add a default severity scale and one worked finding.
- [x] **T17** `review`: state how it differs from Validate, Evaluate and a native code review.
- [x] **T18** `validate`: cover intermittent results.
- [x] **T19** `research`: make it more procedural and define its verdicts.
- [x] **T20** `evaluate`: unknown gates, a default scale, runs without a user, untrusted content.
- [x] **T21** `investigate`: cut length and handle the no-user case.
- [x] **T22** `analyze`: run real computations, drop author notes, name its neighbors.
- [x] **T23** `define`: reformat after T08.
- [x] **T24** Remove author-facing disclaimers from every body.
- [x] **T25** Cut default-behavior restatements, guided by the T12 results.
- [x] **T26** Standardize the skeleton.
- [x] **T27** Add one compact worked example per skill.
- [x] **T28** Unify the untrusted-content rule.
- [x] **T29** Align the Claude manifest with the Codex one.
- [x] **T30** Stop hardcoding "eight".
- [x] **T30a** Fix the Codex manifest and marketplace against the current docs.
- [x] **T31** Strengthen `scripts/check.py`.
- [x] **T32** Test the checker.
- [x] **T33** Extend CI (`.github/workflows/validate.yml`).
- [x] **T34** Add `.gitattributes` with `* text=auto eol=lf`.

## P3 — Done: docs and repository

- [x] **T35** Rewrite `README.md` for users.
- [x] **T36** Make `docs/INSTALL.md` exact.
- [x] **T37** Run and record a real install on both hosts.
- [x] **T38** Add `CHANGELOG.md` and tag releases.
- [x] **T39** Add a short `AGENTS.md` / `CLAUDE.md` for contributors.
