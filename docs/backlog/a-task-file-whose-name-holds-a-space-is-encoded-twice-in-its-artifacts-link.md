---
worth: later
where: src/lem/board/views/artifacts/addresses.py:tab_href
added: 2026-12-11
---
# A task file whose name holds a space is encoded twice in its Artifacts link

encoded gives read%20me.txt, task_href quotes the tab again to read%2520me.txt, the viewer gets read%20me.txt, which matches no file, so the link opens no file; the base has the same code

Seen outside the change by review round 1 of task artifacts-tab-rethought (2026-12-11); the base commit has it.
