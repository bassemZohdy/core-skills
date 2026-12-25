# Release checklist

Publish only after the checks in this list and CI pass.

- [x] Create a single repository and plugin identity. The plugin identity is `reasoning-skills` (renamed from `core-skills` after the Claude directory refused that name); the repository stays `core-skills`.
- [x] Preserve the reviewed `define`, `review`, and `validate` definitions from `ai-skills`.
- [x] Scaffold the other five skills.
- [x] Replace five initial placeholders with their existing upstream implementations from merged PRs #21–#24.
- [x] Run behavioral evaluations on realistic tasks and check the borders between skills: two behavior cases per skill, and trigger cases with near-misses that belong to a sibling. The numbers are small and a model judges them (`docs/EVALS.md`).
- [x] Add evaluation coverage beyond structural checks: 201 cases in `plugin/evals/` and 35 in `tests/fixtures/`, all started by hand (D6 in `TODO.md`).
- [x] Confirm plugin installation on supported Claude and Codex versions: Claude Code 2.1.322 and Codex 0.167.0 on Windows, from the GitHub source, 2026-11-11 (CLI install, and one skill invoked on each host; see `docs/SMOKE-TEST.md`). Update from 0.1.2 to 0.1.3 on Claude Code 2.1.358 and Codex 0.180.0 on Linux, 2026-12-24 (no skill invoked); from 0.1.3 to 0.1.4 on the same versions, 2026-12-25 (no skill invoked).
- [x] Decide and verify project-wide licensing and attribution (Apache-2.0; `LICENSE` identical to upstream; README states license and author).
- [x] Versioning: the Claude, Codex and Antigravity manifests carry the same version, now `0.1.4` (`check.py` enforces it). Bump them together on a release.
- [x] Baseline acted on: 3-run with/without run (16 cases, $7.01), plugin 44/48 vs baseline 38/48 criteria passes; see `docs/EVALS.md`.
- [x] Trigger descriptions rewritten (T06-T08); 48 trigger cases, 2 runs: all 24 near-misses passed, 21 of 24 should-fire cases fired in both runs (`docs/EVALS.md`).
