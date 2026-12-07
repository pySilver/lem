---
worth: later
where: src/lem/model/asks/change_back.py:reverses
added: 2026-12-07
---
# A change and its exact reverse under one decision tell the pull request of a No the owner did not give

The owner's help D on a breaker of a task changes criterion 2 from "A" to "B": change X and its
change ask, ask 1. He answers Yes. Later the session records `lem decisions criterion SLUG
--changed 2 --was B --now A --decision D`. The decision is his help, so `change_ask.helped` is
true, and change Y and its ask, ask 2, are written; ask 2 waits. `reverses` pairs two changes by
their approval, criterion, decision and swapped texts, and never looks for his No
(`change_ask.REFUSED`), so `backs_of` pairs X with Y. `src/lem/model/landing/green.py:changed`
puts both ids of a pair in `undone` before it calls `change_back.unconfirmed`, so it gives no
`criterion-changed` reason while ask 2 waits, and `src/lem/app/landing/pr_changes.py:undone_line`
writes "criterion 2: no change. It was changed to "B" (decision D), and changed back on the
owner's No" into the pull request. He gave no No. `change_ask.flat` also drops a last full stop,
so "A." and "A" pair too. The criterion ends at its approved text, so no wrong criterion goes
through, but the pull request states an answer of his that is not on record. Found by review 2
of the task decision-pages-put-the-decision-first (should 1), which review 1 named as nit 2.

The repair pairs `later` with `change` only when an ask of `change` holds his No, so only the
change back that `change_back.answered` writes pairs. Its case records the exact reverse under the
same decision after his Yes, and asserts that `green.changed` keeps a reason that ends in
`green.WAITS`.
