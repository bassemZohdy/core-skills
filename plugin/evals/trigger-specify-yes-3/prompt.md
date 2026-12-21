---
max_turns: 2
runs: 3
allowed_tools: [Read, Glob, Grep, Skill]
tags: [trigger, heldout]
---

We need a requirements spec for exporting invoices to CSV: finance must be able to filter by month, amounts must match the ledger to the cent, and the column order is still being discussed. Keep it implementation-free.
