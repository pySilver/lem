---
worth: later
where: src/lem/app/skill_folder.py:found
added: 2026-12-21
---
# the breaker looks for the page skill in the configured session's agent, not in the defender's

in a task whose session runs on Codex and whose planner seat is Claude Code, with plannotator-visual-explainer installed only where Codex finds it, the defender cannot load the skill, and its breaker with no --explainer meets the unnamed refusal because skill_found says the skill is there; no block is written, so the page's recovery route never starts; the defender gets a refusal it reads

Seen outside the change by review round 1 of task match-worker-seats-and-steps (2026-12-21); the base commit has it.
