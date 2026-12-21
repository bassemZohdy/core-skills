---
max_turns: 2
runs: 3
allowed_tools: [Read, Glob, Grep, Skill]
tags: [trigger, heldout]
---

Specify the contract for the response our public API returns when a client is over its rate limit: the client gets a clear signal and a time to retry. Whether limits are per key or per user is still open.
