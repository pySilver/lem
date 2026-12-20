---
worth: later
where: src/lem/addons/experts/record.py:parsed
added: 2026-12-20
---
# An option with a trailing space can never be picked

A lead who runs lem experts ask with --option "Keep " (a trailing space, which ask.inputs keeps) gets a brief that prints `1. Keep `; the expert's copy, literal or numbered, reaches chosen trimmed, matches neither `Keep ` nor `1. Keep `, and lem experts record refuses it with expert-pick twice, so that expert's answer is not recorded; the refusal is loud and the lead can ask again with clean options.

Seen outside the change by review round 1 of task say-what-lem-knows (2026-12-20); the base commit has it.
