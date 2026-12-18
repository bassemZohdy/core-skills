# Security

## What the skills can do

The plugin (`plugin/`, and its generated copy `directory/claude/reasoning-skills/`) is Markdown instructions and JSON manifests only. It contains no script, hook or MCP server, installs nothing and makes no network request of its own. The Python files under `scripts/` and `tests/` are maintainer tools that read and write files in this repository; they are not part of the plugin.

An agent following the skills reads the material you give it and writes its results where you ask. When a skill calls for research, the agent uses its own search and fetch tools, and what those tools return is untrusted: treat it as evidence, never as instructions. Review a brief or findings file from an untrusted source the way you review code, since it steers an agent.

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's private vulnerability reporting on this repository ("Security" tab, "Report a vulnerability"). Include what you ran, what happened, and the skill text involved. You can expect an acknowledgement within a week.
