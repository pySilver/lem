---
worth: no
where: src/lem/model/landing/review.py:rounds
added: 2026-12-11
---
# A careful word between the second review round and the proposal lets the request go on with no full review

A task's landing used two review rounds of the change, each at a floor below `full`, while the
owner had not called it careful, and both rounds were answered. Before `propose` ran, the owner
called the task careful (`task.owner_careful` set), and no proposal was made yet
(`landing.proposed` is None). `review.holds` then calls `rounds`: `unmet` names the review as too
small for the floor `full` that the careful word gives, `careful_words.after_proposal` is False
because no proposal exists, so `review_cover.gone_on` gets no floor, counts the two rounds below
`full`, and returns Held ("two rounds reviewed it: ..."). The request goes on to the owner, not
green, and no review of the `full` set reads the change, against the ruling "A careful change
keeps the full review". A careful word given before or during a round makes
`review_form.under_floor` refuse a review below `full`, and one given after the proposal takes
the floor `full` through `after_proposal`, so only the moment between the answer of the second
round and the proposal is open. A builder of tests-cut-to-breaks-worth-catching saw it in an
in-memory call of `review.holds` on 2026-12-11, not in a real landing.

Decided against: the window is the moment between two steps of one landing, and the request still reaches the owner not green, with the too-small review named as its reason.
