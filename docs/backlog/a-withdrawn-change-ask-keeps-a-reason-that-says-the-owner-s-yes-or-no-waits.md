---
worth: later
where: src/lem/model/asks/change_back.py:unconfirmed
added: 2026-12-07
---
# A withdrawn change ask keeps a reason that says the owner's Yes or No waits

Breaker 1 of a task gets the owner's help, and `lem decisions criterion SLUG --changed 3 ...
--decision HELP` records the change of criterion 3 and its change ask, a Yes or No question. The
session then withdraws that ask with `lem ask close SLUG ID --why ...`: its question is no longer
open, and it is not answered. `src/lem/model/decisions/asked_change.py:changeable` reads a wait
through `made.waiting` (a question `open`), so it now lets new changes of criterion 3 through. But
`unconfirmed` counts the ask as waiting while no question is `answered`. So `green.changed` keeps
the reason "the owner has not confirmed it: his Yes or No on it waits", and `pr_changes.one_line`
writes "The owner has not confirmed it: his Yes or No on it waits." into the pull request. He has
no ask to answer, and only a later approval of the criteria clears it. The request stays not
green, so this is no false green, but the pull request tells him that a Yes or No waits when no
ask is left for him. Found by review 2 of the task decision-pages-put-the-decision-first (should
3).

The repair gives both one predicate of a change ask that waits, and gives a withdrawn change ask a
reason that says it was withdrawn.
