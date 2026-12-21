---
worth: later
where: src/lem/model/landing/green_words.py:taken_by
added: 2026-12-21
---
# the pull request names two experts' answers as taken by one expert when one adviser runs here

A lead logs an experts' pick that two experts answered on a machine where only one expert of seats.experts can run at the log's time; saved writes one adviser, who in pr_decisions finds two answers and falls back to taken_by, which says "one expert" for one adviser, so the owner reads "by one expert" beside two answers in the pull request; the green state is not touched, since experts.settled reads only the answers and their families.

Seen outside the change by review round 3 of task keep-the-experts-answers (2026-12-21); the base commit has it.
