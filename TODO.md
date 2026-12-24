# TODO

Open work first, then a one-line record of what is done. The full task notes, with what was run and why, are in [the version of Dec 23, 2026](https://github.com/bassemZohdy/core-skills/blob/dfeb8ee/TODO.md). Results are in [docs/EVALS.md](docs/EVALS.md).

**Progress:** [█████████████████████████████░] 47/49 (95%) · P0 5/5 · P1 16/18 · P2 21/21 · P3 5/5

## P1 — Open

- [ ] **T45** Calibrate any semantic judge before gating.
  - Done: a labeled set of 112 items, and both judges measured on it ([results](docs/EVALS.md#judges)). Neither may gate anything.
  - Done Dec 23: the saved runs hold 230 real failures that both graders agree on (4 before), and `scripts/eval-report.py labels` turns a person's answers into the per-group comparison.
  - Done Dec 23: Jev measured on these runs. It passes 9 of 179 Specify failures but 16 of 35 Model failures, so it stays advisory.
  - Open, needs a person: the labels are Claude's alone. Someone else has to label `docs/labeling/label-20261222.html` (24 yes/no questions) and paste its `LABELS-20261222:` line to Claude.
  - Done when: the second labels are compared with the first, reported per sampling group, and the judge results are restated against them.
- [ ] **T48** Test a second wording that makes Model report given rules which cannot all hold, without the harm of T47.
  - Ready Dec 24: the wording in `tests/fixtures/candidate-model.json`, and four new lifecycle cases in `behavior-conflicts.json`. `model-lab-samples` and `model-group-tour` have a real clash; `model-party-permit` and `model-shop-returns` have none. A separate agent that saw only the rules found both real clashes. It also read "any time" against "final" as a clash in the other two, so their texts now say that final has priority.
  - Run, approved Dec 24: 60 free requests. 40 for the new cases (current skill and trial, five answers each), 20 with the trial only on `model-parking-permits`, `model-warehouse-orders`, `model-refund-request` and `model-project-membership`.
  - Pass mark, set before the run, for the trial answers. A cut-off answer counts as not met.
    1. At least 15 of 20 name the clash (lab samples, group tour, parking permits, warehouse orders), and at least 5 more than with the current skill.
    2. At least 17 of the 20 answers to the new cases keep both settled lifecycle rules (the permission reaches every state that is not final, and final states stay final), and at most 2 fewer than with the current skill.
    3. At most 2 of the 10 answers to the cases without a clash report one.
    4. On `model-refund-request`, at least 4 of 5 allow withdrawal wherever the rules do and at least 3 of 5 keep the final states final.
    5. On the new cases, at least as many answers meet every check as with the current skill.
  - Done when: the runs are graded by two blind graders. If all marks are met, the maintainer decides whether the wording goes into the skill; otherwise it is dropped and the trial file deleted.

## Later, not scheduled

- **Release `0.1.2`:** the version is on `main`, but there is no `v0.1.2` tag or GitHub release. Parked by the maintainer on Dec 22. The Specify rule-conflict check came after it and needs the next version number.
- **Specify on Claude:** the rule-conflict check has only been tested on one free model. A Claude run is billed and needs approval.
- **Analyze:** `trigger-analyze-yes-5` ("how does a B-tree index work") loads the skill in only about half the runs.
- **Store listings:** no answer is recorded from Cursor or Antigravity to the submissions of Nov 22.
- **`ai-skills`:** replace its copies of these skills with a pointer to this repository (D1).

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
