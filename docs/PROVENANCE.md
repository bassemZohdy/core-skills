# Provenance

The original eight skills in `plugin/skills/` were migrated from [`bassemZohdy/ai-skills`](https://github.com/bassemZohdy/ai-skills) `main`.

## Upstream pin

| | |
| --- | --- |
| Upstream repository | `bassemZohdy/ai-skills` |
| Upstream commit compared | `851945057f97be8fc13fd3d7bc6467200f7dc8a2` (2026-11-10) |
| Comparison method | Git blob hashes of each `SKILL.md` (and `LICENSE`) against this repository at `7849588`; checked 2026-11-11 |
| Result at `7849588` | All eight skills and `LICENSE` identical to upstream |

The migration did not change the upstream repository. On 2026-12-24 its copies of these eight skills were removed (`db9114e`), and its README now points here. The compared versions stay in its Git history. It is private and has been archived since 2026-12-26.

## Per-skill record

| Skill | Upstream blob (`SKILL.md`) | Status here |
| --- | --- | --- |
| analyze | `905e6b63f8e6cb81ca855164ed92756feb9da41e` | Edited here (TODO T06/T07): description rewritten as a trigger; also T10/T22/T24/T28 (relationships, removed Specializations and disclaimers, untrusted-content wording); Model or Design boundary documented; description extended 2026-12-22 for short cause-from-numbers questions (1/12 runs before, 14/14 after) |
| define | `de569d6b65bcc02bad917eb3b140f7642b69ba35` | Edited here (TODO T06/T07/T08): description rewritten as an on-demand trigger; also T10/T28 (relationships, untrusted-content wording); Specify boundary added; Model or Design boundary documented |
| evaluate | `70b2912aac7c40366d23464308ad410f6a7ec426` | Edited here (TODO T01: removed upstream-only references; T06/T07: description); also T10/T24/T28 (relationships, removed disclaimers, untrusted-content wording); description extended 2026-11-19 for the `trigger-evaluate-yes-7` miss (re-run 3/3); Model or Design boundary documented |
| investigate | `c0cfc157180736009a06ab10df1cd11417d08a2a` | Edited here (TODO T01: removed reference to a non-existent Interview skill; T06/T07: description); also T10/T24/T28 (relationships, removed disclaimers, untrusted-content wording); Specify boundary added |
| plan | `0c4b632338d53118f3dfad8e07cbd63ccdb66446` | Edited here (TODO T06/T07): description rewritten as a trigger; also T10/T24/T28 (relationships, removed disclaimers, untrusted-content wording); Specify boundary added; Model or Design boundary documented |
| research | `cc5bea16921dbd2b77bb2988dc77a9d8eb307d18` | Edited here (TODO T01: removed upstream-only references; T06/T07: description); also T10/T24/T28 (relationships, removed disclaimers, untrusted-content wording); Specify boundary added |
| review | `51cbe0c3ccdce587630565e24a60f881ff049761` | Edited here (TODO T06/T07): description rewritten as a trigger; also T10/T28 (relationships, untrusted-content wording); description extended 2026-11-19 for the `trigger-validate-yes-3` miss (re-run 3/3); example file name in the Major finding reworded 2026-12-14 for the directory text scan; Specify boundary added; Model or Design boundary documented |
| model | Not migrated | Added here: format-independent system and domain representations.; "at any time" rule, step for rules that cannot last, and output line added 2026-12-25 |
| design | Not migrated | Added here: solution structure, responsibility boundaries, and interface decisions. |
| specify | Not migrated | Added here: observable requirements, scope, acceptance criteria, and unresolved decisions.; Model or Design boundary documented; rule-conflict step and output line added 2026-12-23 |
| validate | `82817581c798104852f1a6d47c5d2de89d4c6268` | Edited here (TODO T06/T07): description rewritten as a trigger; also T10/T28 (relationships, untrusted-content wording); Specify boundary added |

`LICENSE` (Apache-2.0) is identical to upstream: `d645695673349e3947e8e5ae42332d0ac3164cd7`.

From this point the skills in this repository may diverge from upstream. Update the "Status here" column whenever a skill is edited.

## Origin of each skill

- Specify, Model, and Design originated in this repository and have no upstream blobs.

- Analyze, Research, Evaluate, Plan and Investigate originated in merged upstream PRs #21–#24.
- Define, Review and Validate were already present on upstream `main`.

## Review status

Editorial and structural review was done upstream. Behavior and skill picking were tested here on Claude Code and on one free model (`docs/EVALS.md`). On other hosts only a Codex install and one invocation were tried (`docs/SMOKE-TEST.md`). Task numbers such as T06 refer to `TODO.md`.
