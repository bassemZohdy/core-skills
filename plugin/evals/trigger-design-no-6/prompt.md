---
max_turns: 2
runs: 3
allowed_tools: [Read, Glob, Grep, Skill]
tags: [trigger, heldout]
---

Review this architecture note for risks without rewriting it: 'Workers write directly to the orders table; the order service re-reads it every minute.'
