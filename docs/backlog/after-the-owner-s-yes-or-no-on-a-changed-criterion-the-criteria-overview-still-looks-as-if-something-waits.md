---
worth: later
where: src/lem/board/views/criteria/glance.py:approved_of
added: 2026-12-20
---
# After the owner's Yes or No on a changed criterion, the Criteria overview still looks as if something waits for him

The owner's help on breaker 2 changes criterion 1 of an approved list of 2 (decision 2), and Lem
asks his Yes or No. He answers Yes. Green counts no change, and the Criteria overview's flags and
change rows say that the change is his and no cause of not green. The overview's verdict still
says "You approved 2 criteria; 1 changed after, by decision 2" with the look `you` and the
warning icon, and the strip's step "1 changed after" (`changes_step`) has the same look, because
both read every change since the newest approval (`changes_of(...).changes`), not the set that
`green.counted` gives. The same holds after his No and its change back. The look `you` is the
board's sign that something waits for the owner, and nothing waits.
