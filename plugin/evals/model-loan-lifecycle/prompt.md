---
max_turns: 6
allowed_tools: [Read, Glob, Grep, Skill]
tags: [behavior, heldout]
---

Model the lifecycle of a library book loan in text. A loan starts as Borrowed. Returning the book closes the loan. Past the due date, a loan becomes Overdue; an overdue book can still be returned, which closes the loan. After 60 days overdue, the loan becomes Lost. Paying for a lost book closes the loan. A closed loan is final. Whether a lost book that turns up can still be returned is not specified.
