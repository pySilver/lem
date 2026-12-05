---
worth: no
where: src/lem/records/record.py:Record
added: 2026-12-05
---

# A whole-record write of the release before drops the keys it does not know

A task's record holds keys that the release before does not know: `went_alone`,
`held_withdrawal`, `after_yes`, and `went_on`, which a go-on after a breaker carries. When a
process of the release before (0.4.24) writes that record whole during an update, msgspec decodes
it into the old `Record` and encodes it back with none of those keys. The newer release then reads
the go-on with no `went_on` mark, takes it for a go-on of 0.4.24, and moves the owner's "go alone"
to the moment of its open, which puts the task back on the night's path.

Decided against: only a save of the old board server in the seconds of an update's hand-over meets it, a gap the personas accepted in question 1 of the plan talk of `docs/plans/2026-12-05-go-alone-second-review-fixes.md`
