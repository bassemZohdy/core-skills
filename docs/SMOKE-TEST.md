# Install smoke test

Run after a change to manifests or marketplaces, and before tagging a release. Use a scratch config directory so your own setup is untouched: set `CLAUDE_CONFIG_DIR` (Claude Code) or `CODEX_HOME` (Codex) to a new empty directory for the commands below, and delete it afterwards. Codex warns that it cannot create PATH aliases when `CODEX_HOME` is under a temp directory; the install still works.

## Claude Code

```text
claude plugin marketplace add <path-or-owner/repo>
claude plugin install reasoning-skills@reasoning-skills
claude plugin list
```

Expect: the plugin is `enabled`, and eleven `skills/<name>/SKILL.md` files exist under `<config>/plugins/cache/reasoning-skills/reasoning-skills/<version>/`. The version shown is the one in the Claude manifest, now `0.1.4`. To see the registered names in a session, run `claude -p --plugin-dir ./plugin --output-format stream-json --verbose --max-turns 1 "ok"` and read the `skills` list in the `init` event: eleven `reasoning-skills:<name>` entries and no bare `plan` or `review`.

## Codex

```text
codex plugin marketplace add <path-or-owner/repo>
codex plugin list
codex plugin add reasoning-skills@reasoning-skills
codex plugin list
```

Expect: `reasoning-skills@reasoning-skills` shows `installed, enabled` at version `0.1.4`, and eleven `skills/<name>/SKILL.md` files under `<CODEX_HOME>/plugins/cache/reasoning-skills/reasoning-skills/0.1.4/` (no icon since 0.1.1; it lives in `branding/` for listing uploads). Invoking a skill (`$plan`) needs a signed-in Codex, which a scratch home does not have; run `codex exec '$plan ...'` in your real config, then run `codex plugin remove` and `codex plugin marketplace remove` to undo it.

## Record

Write the date, host versions, source used (local path or GitHub), and the result in the release checklist.

## Results

| Date | Host | Source | Result |
| --- | --- | --- | --- |
| 2026-11-11 | Claude Code 2.1.322 | GitHub `bassemZohdy/core-skills` at f856710 | installed, enabled, 8 skills, version = commit SHA |
| 2026-11-11 | Claude Code 2.1.322 | installed copy from GitHub at 000d08f, loaded with `--plugin-dir` | `/reasoning-skills:plan` ran and followed the skill |
| 2026-11-11 | Codex 0.167.0 | GitHub `bassemZohdy/core-skills` at f856710 | installed, enabled, 0.1.0, 8 skills and icon |
| 2026-11-11 | Codex 0.167.0 | GitHub, real Codex config, removed afterwards | `$plan` ran: Codex said it would use the plan skill and returned the three requested lines |
| 2026-12-24 | Claude Code 2.1.358 and Codex 0.180.0, on Linux | GitHub `bassemZohdy/core-skills` at 01bb3aa | installed, enabled, 0.1.2, 11 skills |
| 2026-12-24 | Claude Code 2.1.358 | local clone, moved from the first 0.1.2 (1c902bc) to 0.1.3 | `claude plugin marketplace update` and `claude plugin update`: from 0.1.2 to 0.1.3, 11 skills, the new Specify step is there. With the new text under the old number it reported "already at the latest version" and kept the old text |
| 2026-12-24 | Codex 0.180.0 | local clone, moved the same way | stayed at 0.1.2 until `codex plugin add` was run again, then 0.1.3, 11 skills, the new Specify step is there |
| 2026-12-25 | Claude Code 2.1.358 | local clone, moved from 0.1.3 (0685917) to 0.1.4 | `claude plugin marketplace update` and `claude plugin update`: from 0.1.3 to 0.1.4, 11 skills, the new Model step is there |
| 2026-12-25 | Codex 0.180.0 | local clone, moved the same way | `codex plugin add` run again: 0.1.4, 11 skills, the new Model step is there |
