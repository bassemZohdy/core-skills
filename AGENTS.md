# Contributor notes

Instructions for humans and coding agents working in this repository.

- **Skills live only in `plugin/skills/<name>/SKILL.md`.** Both the Claude plugin and the Codex plugin point at that directory. Never copy definitions into platform folders.
- **The Claude plugin directory edition is generated.** `directory/claude/reasoning-skills/` is the folder the listing at claude.ai reads: `plugin/` plus the listing links and icon, written by `python scripts/build_claude_directory.py` from `directory/claude/config.json`. It is the one allowed copy of the skills. Never edit it by hand; after any change under `plugin/`, run the script (the tests fail when the committed copy is stale).
- **Before committing, run** `python scripts/check.py` and `python -m unittest discover -s tests`. For manifest or marketplace changes also run `claude plugin validate .` and `claude plugin validate ./plugin`.
- **Editing a skill:** update its row in `docs/PROVENANCE.md` ("Status here"); the skills no longer match upstream byte for byte once edited. Frontmatter must stay flat `key: value` lines; quote a value that contains `: ` or ` #`. Keep `SKILL.md` under 500 lines and descriptions under 1024 characters (enforced by the checker).
- **Skill outline:** every skill ends with `## Outcomes` (where it has outcome states), `## Output`, `## Relationship to other skills`, and `## Examples`, using exactly those names (checked). The middle is skill-specific: `## Inputs`, `## Principles`, and a numbered `## Workflow` where the task is a sequence; define, review, and validate keep topic headings because they are not sequential.
- **Versioning:** the Claude manifest pins `version` (added 2026-12-05 so the directory scan treats it as a new version; it supersedes the versionless policy of decision D2 in `TODO.md`). Keep it equal to the Codex and Antigravity versions (`check.py` enforces this) and bump all three together on a release; a pinned version blocks Claude Code updates until the string changes.
- **Leave `LICENSE` as is** (identical to upstream) unless the maintainer decides on a copyright notice. Do not invent a year or owner.
- **Line endings are LF** (`.gitattributes`). Do not commit CRLF.
- **Do not claim** marketplace approval, install success, or behavioral quality that has not been tested. Record what was run and on which host version.
- **Open work** is tracked in `TODO.md`. Tick a task only after its stated check passes; leave partly done tasks unticked with a note. `python scripts/progress.py TODO.md` prints the progress bar and refreshes the `**Progress:**` line.
