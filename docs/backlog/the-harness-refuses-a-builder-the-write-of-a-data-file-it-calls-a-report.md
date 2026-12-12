---
worth: no
where: agents/lem-builder.md
added: 2026-12-12
---
# The harness refuses a builder the write of a data file it calls a report

In task judge-and-dialectic-start-lean, task 2's builder ran the replay of 40 questions and then
had to write the replay's report, a file the plan asks for in the task directory. Claude Code
refused its Write of `replay/data/report-head.md` and `replay/data/report-tail.md` with
"Subagents should return findings as text, not write report files", and the builder stopped with
the report not written (the task directory's `reports/02-replay.md`). The lead then made
`replay/report.md` by running the builder's own `replay/scripts/report.py`. Rule 9 of
`agents/lem-builder.md` already takes a refused report file into the builder's reply; a data file
of the plan that the harness reads as a report gets the same refusal.

Decided against: the lead made the file with the builder's script in one step, and nothing was lost.
