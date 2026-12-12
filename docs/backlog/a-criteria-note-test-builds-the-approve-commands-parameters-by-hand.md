---
worth: no
where: tests/unit/owner/test_criteria_note.py:approved_alone
added: 2026-12-11
---
# A criteria note test builds the approve command's parameters by hand

`tests/unit/owner/test_criteria_note.py`, `approved_alone`, builds the dict of Click's parameters
of `lem criteria approve` by hand instead of calling the command. When the task
owner-word-and-builder-reach-held-in-code added `--typed` and `--reply` to the command, 5 cases of
that file failed with `KeyError: 'typed'` (its builder's report 03), since the hand-built dict
lacks the new keys; the builder made the command read the flags with `given.get(...)` to keep
them green. Each later flag of the command meets the same.

Decided against: only a builder who adds a flag meets it, and the failure names the key at once
