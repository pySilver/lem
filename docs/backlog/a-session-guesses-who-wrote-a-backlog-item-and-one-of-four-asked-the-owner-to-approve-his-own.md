---
worth: yes
where: skills/lem/stages/new.md:The request
added: 2026-12-05
---
# A session guesses who wrote a backlog item, and one of four asked the owner to approve his own

In the proof of 2026-12-03 four fast-track tasks opened at 07:23 UTC, each from a backlog item of
this repository. Tasks `folded-column-keeps-amber-sign`, `serve-log-notes-problem-once` and
`red-check-setup-keeps-output` approved their criterion in his name. Task
`serve-remove-keeps-outer-repository` read its item as somebody else's (`someone_else: true` in its
shape, `request by: someone else` in its brief), so its criterion waited for his yes from 07:24:55
to 07:44:11: one act and 19 of the task's first 24 minutes. `git log --diff-filter=A` gives the
same author for all four items.

The rule is a judgment of the session: step 4 of "The request" in `stages/new.md` says the
requester is "the author of the item's file in `git log`; in doubt it is somebody else's", and
`lem task read --someone-else/--owner-wrote` records what the session chose. No command reads the
fact. The criteria's ask then says nothing of why it waits: `model/asks/criteria_above.py`
(`above_of`) has no part for the reason that `app/criteria/mode.py` (`not_his`) gives, so he saw
"the criteria wait for the owner" and the criterion.

What a reader could get wrong: a command that compares the item's author with the checkout's git
user does not settle it here. On this Mac the items' author and `git config user.name` and
`user.email` differ in both name and address, though both are the owner, so a plain comparison
calls all four items somebody else's. The fix needs a fact Lem does not hold today (the
developer's own identities), or the opposite default for an item of the repository's own backlog.

Surfaced in the proof of 2026-12-03 (F2), checked against main at 2c750e697 on 2026-12-05.
