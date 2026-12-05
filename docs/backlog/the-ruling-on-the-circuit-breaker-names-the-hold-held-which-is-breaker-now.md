---
worth: later
where: docs/rulings/rulings.md
added: 2026-12-05
---
# The ruling on the circuit breaker names the hold held, which is breaker now

The bullet "Only a circuit breaker stops a task, with a document." of `docs/rulings/rulings.md`, in
"Who holds a task, and when it stops", says "A breaker writes `held`; a machine failure is
`blocked`". The hold table of `skills/lem/SKILL.md` ("Where a task keeps its state") has the rows
`owner`, `breaker`, `blocked`, `parked` and `release`, and no row `held`: a breaker writes the hold
`breaker`. Each session that changes Lem reads the rulings whole first (`AGENTS.md`, "The owner's
rulings"), and there it reads a hold that the code no longer has. A ruling's words change only on
the owner's word, so the task instruction-files-get-smaller left the bullet as it is.
