---
worth: later
where: skills/lem/harness/claude-code/second-opinion.md
added: 2026-12-21
---
# The plan talk's Codex reviewer waits for hours at Codex's prompt on new or changed hooks

In the autonomous task keep-the-experts-answers on 2026-12-21, Lem's interactive Codex reviewer of
the plan talk (the defender of `prompts/defender.md`, which `plan-talk.md` and
`second-opinion.md` of the Claude Code harness start) stopped at Codex's own prompt "Hooks need
review: 4 hooks are new or changed". It waited there from 01:41Z to 08:21Z, almost 7 hours.

No stage text handles that prompt. No kind of `lem seat failed` fits it, and `lem ask put` refuses
every ask in an autonomous task, so the owner learned of it only from the session's waiting mark.
A task that runs without him stays stopped until he looks at the terminal. `second-opinion.md`
handles the other first-start prompt of Codex, "Trust this folder?", but not this one, which Codex
shows again each time a hook is new or changed.
