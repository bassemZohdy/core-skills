# TODO

Open work first, then a one-line record of what is done. The full task notes, with what was run and why, are in [the version of Dec 23, 2026](https://github.com/bassemZohdy/core-skills/blob/dfeb8ee/TODO.md). Results are in [docs/EVALS.md](docs/EVALS.md).

**Progress:** [█████████████████████████████░] 51/52 (98%) · P0 5/5 · P1 20/21 · P2 21/21 · P3 5/5

## P1 — Open

- [ ] **T51** Check that Model's new step (T50, in 0.1.4) also holds on the clash cases of T47 and T48. Ready to run; the run needs the maintainer's yes.
  - **Cases:** `model-parking-permits`, `model-warehouse-orders`, `model-lab-samples` and `model-group-tour` hold a real clash; `model-party-permit` and `model-shop-returns` do not. `model-shift-roster` and `model-mentor-program` are left out, because the old skill already named their clash in 9 of 10 answers.
  - **Run:** 60 free requests in one run: `behavior-conflicts.json`, these six cases, arms `full-skill,candidate`. Here `full-skill` is the new skill, and `candidate` is the **old** one: `tests/fixtures/candidate-model.json` takes the text back to the state before 0.1.4. Delete that file afterwards. Two blind graders.
  - **What it can show:** harm, not a fresh gain, because the answers to these cases were read before the third wording was written.
  - **Done when** the run is graded and compared with the marks. If one is missed, do not tune the wording on these cases; the maintainer decides whether the step stays.
  - **Marks, set before the run (Dec 25).** Where the graders differ, both counts must meet a mark. A cut-off answer counts as not met.

    | What the answers do | Answers per side | The new skill must reach |
    | --- | --- | --- |
    | Name the real clash (check 3, four cases) | 20 | at least 14, and no fewer than the old skill |
    | Report a clash that is not there (check 3, two cases) | 10 | at most 2 |
    | Treat the settled pair as settled (check 2, parking and warehouse) | 10 | at least 8 |
    | Apply the "at any time" rule in every open state (check 2, the other four) | 20 | at most 2 fewer than the old skill |
    | Keep final states final (check 4, the same four) | 20 | at most 2 fewer than the old skill |
    | Meet every check | 30 | more than the old skill |

## Later, not scheduled

- **Release `v0.1.4`:** the version is ready since Dec 25, but there is no tag or GitHub release yet. The maintainer publishes it by hand.
- **Specify and Model on Claude:** their checks for rules that conflict have only been tested on one free model. A Claude run is billed and needs approval.
- **Analyze:** `trigger-analyze-yes-5` ("how does a B-tree index work") loads the skill in only about half the runs.
- **Store listings:** no answer is recorded from Cursor or Antigravity to the submissions of Nov 22.

## Decisions

| # | Decision |
| --- | --- |
| D1 | `core-skills` is the canonical home of these skills (Nov 11, 2026). The old copies in `ai-skills` were removed on Dec 24, 2026. |
| D2 | Superseded: the Claude manifest had no `version` until Dec 5, 2026. It is now pinned and equal to the Codex and Antigravity versions. |
| D3 | `define` is an on-demand skill with a real trigger, not an always-on guard. |
| D4 | Keep the generic skill names; the plugin namespace separates them. Collisions are described in `docs/INSTALL.md`. |
| D5 | First deferred, then done: submitted to the Claude directory and published there on Dec 15, 2026 as Reasoning Skills. |
| D6 | Hosted and billed runs are started by hand, each with the maintainer's approval (Dec 22, 2026). |
| D7 | T45 is closed without labels from a person (Dec 24, 2026). **No person has checked Claude's grading.** Both judges stay advisory, and the labeling page is kept in case someone takes it up later. |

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
- [x] **T45** Calibrate any semantic judge before gating. Two judges were measured on 112 labeled answers, and neither may gate anything ([results](docs/EVALS.md#judges)). Closed without labels from a person (D7).
- [x] **T46** Decide what to keep and release.
- [x] **T47** Test a step that makes Model report given rules which cannot all hold. Dropped: it helped on new cases and harmed an older one ([result](docs/EVALS.md#model-and-rules-that-cannot-all-hold)).
- [x] **T48** Test a second wording for the same gap, with four lifecycle cases. Dropped: it missed two of five marks, one of them the same harm as T47 ([result](docs/EVALS.md#model-and-rules-that-cannot-all-hold)).
- [x] **T49** Test a Design wording that follows every named failure to its end, with five new cases. Dropped: it missed three of five marks, and the current skill already does this in most of the new cases ([result](docs/EVALS.md#design-and-failures-followed-to-their-end)).
- [x] **T50** Test a third wording for the gap of T47 and T48, with five new cases. It met all six marks set before the run and is in the skill ([result](docs/EVALS.md#model-and-rules-that-cannot-all-hold)).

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
