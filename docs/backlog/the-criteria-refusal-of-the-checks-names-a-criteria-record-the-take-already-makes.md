---
worth: no
where: src/lem/app/landing/checks_plan.py:verified
added: 2026-11-30
---
# The criteria refusal of the checks names a criteria record the take already makes

On a standard-track task, `lem land checks` refuses with `criteria` when the criteria on record do
not match the plan committed at the run's tip (`checks_plan.verified`). Its fix says "the lead puts
the plan right and runs lem criteria record SLUG, then retries". Since the checks take the criteria
file into the record before their first command, the next run records the plan itself, so the
`lem criteria record` step of the fix is not needed, and in a landing the repair builder, not the
lead, takes the refusal. A fast-track task never meets this refusal: it has no plan, and
`verified` returns the record as it is.

Decided against: the fix it names still works; one who follows it word for word runs one command more.
