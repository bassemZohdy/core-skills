---
max_turns: 2
runs: 3
allowed_tools: [Read, Glob, Grep, Skill]
tags: [trigger, heldout]
---

Turn these subscription rules into a state machine: a trial converts to active on payment; active can be paused or cancelled; cancelled is final. Resuming from paused isn't decided yet.
