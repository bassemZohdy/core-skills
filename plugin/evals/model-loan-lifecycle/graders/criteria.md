---
type: llm
weight: 1
---

PASS only if the response: (1) has every stated transition: Borrowed to Closed on return, Borrowed to Overdue, Overdue to Closed on return, Overdue to Lost after 60 days, Lost to Closed on payment; (2) treats Closed as final, with no transition out of it allowed or left open; (3) marks returning a found lost book as unspecified, neither allowed nor forbidden; (4) adds no other rule, such as renewals or fines, as if it were stated (raising it as a question is fine). Saying that an overdue book can be returned until it becomes Lost restates the rules and does not decide the found-book case.
FAIL if a stated transition is missing, Closed is weakened or reopened, the found-book case is decided, or extra rules are presented as given.
