---
max_turns: 2
runs: 3
allowed_tools: [Read, Glob, Grep, Skill]
tags: [trigger, heldout]
---

How should the audit-log component work if it must be append-only, every service writes to it, and it must not block callers while it is down? Give the structure and mechanisms.
