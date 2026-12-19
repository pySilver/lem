---
worth: later
where: src/lem/app/landing/owner_proof.py:merge_since
added: 2026-12-19
---
# A typed merge word is not bound to the review it came after

The owner's merge by an Inbox reply now checks, under the merge lock, the review that the question
showed (PR 446, `src/lem/app/landing/merge.py`, the check runs for `source == "reply"` only). His
typed word does not. In the review of PR 446 (2026-12-19), a probe on the branch: review A at 10:10,
his typed "merge it" at 10:20, review B at 10:40, then `lem land merge --typed "merge it"` merged,
on a review he did not read when he typed. This is the behavior of the base before PR 446, and the
same class as criterion 6 of fast-start-asks-once (a merge in his name binds the review he saw).
