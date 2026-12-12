---
worth: no
where: src/lem/hooks/reach_owner.py:matched
added: 2026-12-12
---
# A quoted noun, verb or --by value of a command in the owner's name passes the fault match

with agent_id, matched is False for lem land 'merge' gift-note-in-export --by owner --tip 1 and for lem "land" answer gift-note-in-export --round 3 merge, while the rule refuses both; hooks/run's grep is the same

Seen outside the change by review round 1 of task every-agent-held-to-owner-word (2026-12-12); the base commit has it.

Decided against: only while the guard has failed, and nobody quotes Lem's noun or verb
