---
worth: no
where: src/lem/hooks/reach_owner.py:OWN_TEXT
added: 2026-12-12
---
# A --read inside the owner's typed sentence exempts an approval from the fault match

a helper's lem criteria approve gift-note-in-export --file criteria.md --typed "Yes, use --read-only." gives matched False on a fault, since OWN_TEXT finds --read in the sentence, while the rule refuses it; hooks/run is the same

Seen outside the change by review round 1 of task every-agent-held-to-owner-word (2026-12-12); the base commit has it.

Decided against: only while the guard has failed, and only when his sentence holds Lem's own flag
