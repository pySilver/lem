---
worth: no
where: src/lem/model/owner/alone.py:Alone
added: 2026-12-08
---
# The plan_only of the alone rule's answer is read by no code

`Alone.plan_only` in `src/lem/model/owner/alone.py` is written by `alone.alone` from
`task.plan_only`, and no code in `src/` reads it: `grep -rn "\.plan_only" src/lem` finds only
`task.plan_only` and `asked.plan_only` (read on 2026-12-08 in the worktree of
one-contract-autonomous-from-the-start). Only the tests `tests/unit/owner/test_alone_rule.py` and
`tests/unit/owner/test_autonomous.py` compare it. A reader of the rule's answer takes it for a fact
that some code decides by.

Decided against: only a reader of the code meets it, and its removal changes two criteria's tests
