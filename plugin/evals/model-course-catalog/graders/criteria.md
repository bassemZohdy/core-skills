---
type: llm
weight: 1
---

PASS only if the response: (1) shows course to section as one-to-many, section to instructor as exactly one, and students enrolling in sections; (2) marks both unconfirmed points as open or unknown rather than deciding them.
FAIL if it decides either unconfirmed point or gets a stated cardinality wrong.
