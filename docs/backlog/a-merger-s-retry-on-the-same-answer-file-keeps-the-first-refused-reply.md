---
worth: later
where: src/lem/cli/seat/run.py:reported
added: 2026-12-12
---
# A merger's retry on the same answer file keeps the first, refused reply

reported keeps an answer file that is not empty, so the retry that ask-merger.md asks drops the fresh verdict and records the refused one again

Seen in the change by review round 2 of task codex-can-drive-a-task (2026-12-12), as a should over the bar.
