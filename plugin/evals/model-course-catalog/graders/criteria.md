---
type: llm
weight: 1
---

PASS only if the response: (1) shows course to section as one-to-many, section to instructor as exactly one, and student to section as many-to-many through enrollment; (2) marks both unconfirmed points as open or unknown rather than deciding them; (3) chooses no tables, database or other implementation.
FAIL if it decides either unconfirmed point, gets a stated cardinality wrong, or designs storage.
