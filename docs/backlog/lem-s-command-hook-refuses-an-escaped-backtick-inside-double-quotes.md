---
worth: later
where: src/lem/hooks/shell_parts.py:code_of
added: 2026-12-21
---
# Lem's command hook refuses an escaped backtick inside double quotes

In the task show-the-original-criterion on 2026-12-21, the lead logged a decision whose text named
a command as code, with an escaped backtick inside a double-quoted argument:
``lem decisions log SLUG --chose "names \`codex resume\`" ...``. Lem's command hook refused the
call with "a quote that does not close". Bash reads `` \` `` inside double quotes as a plain
backtick, so the command was valid. The lead wrote the line again in single quotes, and that
passed.

So every agent that puts a code mark into a double-quoted argument of a `lem` call (a decision, a
state line, a criterion) loses one try, and finds the single-quoted form again by itself.
`skills/lem/stages/plan-criteria.md` gives the single-quoted form for one case; the hook still
refuses the valid form everywhere.
