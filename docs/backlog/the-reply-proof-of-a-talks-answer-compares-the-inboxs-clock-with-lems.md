---
worth: no
where: src/lem/app/owner/asked.py:question
added: 2026-12-11
---
# The reply proof of a talk's answer compares the Inbox's clock with Lem's

`lem ask took SLUG --typed WORDS --question ASK/N --reply ID` checks that the owner's reply came
after the ask reached him: `app/owner/asked.py`, `question`, takes that moment from `Receipt.at`,
which Lem's clock wrote, and `app/owner/word_reply.py`, `his_reply`, compares it with the reply's
`created_at`, which the Inbox's clock wrote. On one Mac the two clocks agree and the check holds.
The builder of owner-word-and-builder-reach-held-in-code (its report 03d) saw a scratch case
whose fake Inbox clock started at 2026-12-05, behind Lem's clock, refuse a true reply, and set
the fake's clock to now. `app/owner/asked_reply.py` reads the Inbox's own `created_at` of the
ask's message for the same comparison, and `question` does not.

Decided against: Lem and the Inbox it reads run on one Mac, so the two moments come from one clock
