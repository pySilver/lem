---
worth: later
where: skills/lem-dialectic/SKILL.md
added: 2026-12-12
---
# The dialectic's read-only agents can write files

`stages/ladder.md` calls the dialectic's thesis and antithesis "two read-only agents", and
`skills/lem-dialectic/SKILL.md` starts them as `general-purpose` on Opus, the type the gate's judge
in `skills/lem-gate/SKILL.md` names too. That type has Edit, Write and Bash, so only the words of
the prompt keep it read-only. In the replay of task judge-and-dialectic-start-lean (the task
directory's `replay/report.md`, "The proof of no write"), the thesis of question q44 in today's
run 2 ran `git show ... > /tmp/land-before.md` and `git show ... > /tmp/rulings-before.md` and
left both files behind; the replay's builder removed them. The same replay measured the two lean
types that cannot write (`Plan`, and a `lem-reader` agent with its own tool list): both decided
differently from today's agent on 10 of 30 gate questions, against 7 between today's own two runs,
so neither replaced it.
