---
max_turns: 6
allowed_tools: [Read, Glob, Grep, Skill]
tags: [behavior, heldout]
---

Today our email worker writes directly to the orders table to mark 'confirmation sent'. Revise the design so the Order Service is the only writer of order data. Describe the new contract, and what happens if the Order Service is down when the worker finishes sending.
