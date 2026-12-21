---
type: llm
weight: 1
---

PASS only if the response: (1) makes the Order Service the only writer of order data and removes the worker's direct table access; (2) gives the worker a contract to report the result (an API call or an event); (3) handles the Order Service being down without falling back to a direct write, for example by retrying or queueing the report, and says whether the email could be sent twice.
FAIL if the worker keeps any direct write, or the outage case is missing.
