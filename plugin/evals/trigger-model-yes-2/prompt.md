---
max_turns: 2
runs: 3
allowed_tools: [Read, Glob, Grep, Skill]
tags: [trigger, heldout]
---

Model the states of a library book loan as text: borrowed, returned, overdue and lost. A lost book can be paid for, which closes the loan. What happens if a lost book turns up is not specified.
