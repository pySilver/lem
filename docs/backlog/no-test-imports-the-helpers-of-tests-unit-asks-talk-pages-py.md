---
worth: no
where: tests/unit/asks/talk_pages.py
added: 2026-12-11
---
# No test imports the helpers of tests/unit/asks/talk_pages.py

`tests/unit/asks/talk_pages.py` holds `put` and the other helpers of a page over the session, and
no test module imports it: `git grep talk_pages` finds no import on the branch
`feat/question-page-is-the-inbox-thread` or on its base 2c698fcc4. That branch still rewrote its
`put` to seed a talk's page of Lem 0.4.27.

Decided against: only a reader of the tests meets it, and the new suite may take the helpers up.
