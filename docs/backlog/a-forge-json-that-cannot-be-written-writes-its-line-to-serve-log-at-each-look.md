---
worth: no
where: src/lem/board/duties/forge_look.py:kept
added: 2026-12-03
---
# A forge.json that cannot be written writes its line to serve.log at each look

while files.write_whole raises OSError (a full disk, say), each look every 180 s writes 'the forge's look was not written to forge.json: ...' to serve.log, about 480 lines a day (unmeasured estimate from the code), and the board shows nothing

Seen outside the change by review round 2 of task serve-log-notes-problem-once (2026-12-03); the base commit has it.

Decided against: no run of today has a write of forge.json that fails, and the line is the only trace of that failure
