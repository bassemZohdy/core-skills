---
max_turns: 2
runs: 3
allowed_tools: [Read, Glob, Grep, Skill]
tags: [trigger, heldout]
---

Represent our expense approval process as a flow: submit, manager approval, finance approval, payout. A rejection at either approval step sends it back to the submitter. Don't choose any tools.
