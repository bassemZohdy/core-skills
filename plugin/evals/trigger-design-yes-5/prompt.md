---
max_turns: 2
runs: 3
allowed_tools: [Read, Glob, Grep, Skill]
tags: [trigger, heldout]
---

Revise our design so the email worker no longer writes directly to the orders table. Keep the order service as the owner of order data and describe the new contract.
