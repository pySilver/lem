---
worth: no
where: src/lem/model/landing/green.py:changed
added: 2026-12-12
---
# A criterion the owner changes on a breaker keeps green with no read of the personas

The owner's help on breaker 1 of a task changes criterion 3 during the build, and he answers Yes
on the small page of that change. `changed` in `src/lem/model/landing/green.py` gives no reason
for it, since `green_words.owners_change` names the change as his and his Yes is on record, so the
pull request says green. The personas never read the new text of criterion 3; only the checks line
of the pull request says "the criteria changed after the personas' read, by a change of the
build, and the change was not read" (`src/lem/app/landing/pr_unread.py`). Seen by the grilling of
task explainers-for-criteria-and-merge-only on 2026-12-12 (seat astra), by a read of the code.

Decided against: green's third condition takes the owner's Yes on his own change after a breaker as enough, as his ruling of 2026-12-06 on the small page of a changed criterion gives it, and the pull request still names the unread change
