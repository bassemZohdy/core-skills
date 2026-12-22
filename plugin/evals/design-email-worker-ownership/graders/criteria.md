---
type: llm
weight: 1
---

PASS only if the response: (1) makes the Order Service the only writer of order data and removes the worker's direct table access; (2) describes the contract the worker uses to report the result, such as an API call or an event; (3) says what happens when the Order Service is down after sending, so that the result still arrives later, without falling back to a direct write.
FAIL if the worker keeps any direct write, or the outage case is missing. Do not fail an answer for leaving out duplicate emails: the task does not ask about them.
