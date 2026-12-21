---
worth: later
where: src/lem/app/criteria/rewrite.py:taken
added: 2026-12-21
---
# lem criteria rewrite refuses a lead's plan that has no criteria.md

In the autonomous task resume-codex-after-update on 2026-12-21, the lead read the criteria of its
plan with the persona panel, and the personas gave a rewrite of criteria 1 to 5 that kept each
rule. The gate took the rewrites (`gate-rewrites.md` of the task). `skills/lem/stages/plan-criteria.md`
sends a lead to step 6 of `stages/interview.md` for such a rewrite, and that step and
`skills/lem-panel/SKILL.md` name `lem criteria rewrite` as the way to take it. The command refused
with `no-file`: `taken` reads only the task directory's `criteria.md`, which an interview writes
and an autonomous lead's plan does not have. The lead took the rewrites as edits of the plan and
`lem criteria record` (the task's `handoff.md`), so no record keeps each rewrite with the sentence
before it and its persona, and the owner's page cannot show them marked as changed.
