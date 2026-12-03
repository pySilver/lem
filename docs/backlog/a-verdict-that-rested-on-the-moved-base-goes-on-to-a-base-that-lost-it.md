---
worth: later
where: src/lem/model/landing/carry.py:read_carries
added: 2026-12-03
---
# A verdict that rested on the moved base goes on to a base that lost what it rested on

A merge agent's read names a gap on tip T1 (a missing test), and the gap's builder starts and has
no commit yet. Origin's base moves, and the move itself brings that test. A fresh read of T1 on the
moved base says `Verdict: merge.` with `Base: another round.`. Before the round's rebase, origin's
base loses the test again (a revert). The rebase is clean, `carry.latest` takes the newest read of
T1 with a verdict, on any base, and `carry.moved` writes it onto the new tip T2 and the base of
now, without its call on the base. The read of T2 then says merge, `gap_round.tip` is still T1, so
`merge_gap.held` does not hold it, and the merge agent may merge T2 without the test. A throwaway
probe at `af57f86ef` showed the carry (`carry.latest` picked "merge, another round", and the
carried read said "merge" on the base of now); no task record shows the sequence: it needs another
task to add exactly the missing test, and a revert of it inside the gap round.

A verdict goes on to the new tip by design: the merge agent's text says so for `Base: another
round.`, and the checks run on the new base. A rule that a read with a call on the base carries
only onto a base with the tree it read closes this, and makes each round whose base moved once
more take one more read. That trade belongs with the proof of a carry, which
`a-proposal-of-a-rebased-tip-ends-his-approval-after-two-more-clean-rebases.md` holds for the
owner's approval.
