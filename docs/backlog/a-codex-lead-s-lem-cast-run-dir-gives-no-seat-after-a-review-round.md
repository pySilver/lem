---
worth: later
where: src/lem/addons/cast/setup.py:family
added: 2026-12-21
---
# a Codex lead's lem cast run-dir gives no seat after a review round

a Codex lead that runs the persona panel after a review round, in whose pane a Codex reviewer wrote a seatless line, gets family codex and seat null from lem cast run-dir, since review_child sees no other agent's line in that pane and the base's newest line gives the same; lem-panel step 2 then gives no answer for a persona with no Codex seat and criteria-read.md names it; the other personas still answer, and the panel runs mostly before any round

Seen outside the change by review round 2 of task match-worker-seats-and-steps (2026-12-21); the base commit has it.
