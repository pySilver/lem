---
worth: yes
where: src/lem/model/landing/merge_said.py:answered
added: 2026-12-05
---
# The merge question on a moved base gives the base sentence as its reason

Task `serve-log-notes-problem-once` (pull request #192) was proposed not green at 08:33:07 UTC on
2026-12-03 ("the review does not cover this change"). Origin's base had moved by `924d6c075`. The
merge agent's answer was `Verdict: call` with its reason: the request is not green, and two new
backlog items carry a `worth` that rule 6 does not allow. Its second line was `Base: safe` with a
sentence about the commit that moved. The question in his Inbox (thread
`msg_01M8XGQMMHTC06A8QV6TJMKXEB`, 08:36 UTC) said "The merge agent calls the owner." and then the
sentence about `924d6c075`. It did not give the reasons why the merge was his.

The cause is on main. On a moved base, `merge_said.answered` stores the `Base:` line's sentence in
`MergeRead.why` and drops what follows the verdict. `addons/inbox/body.py` (`merge_said`) prints
`read.why` after "The merge agent calls the owner.". The proposal's own reasons for not green do
not reach the question. The attached review holds the whole answer, but the question's text is
what he reads first.

What a reader could get wrong: the attachment does not repair this. The question's one sentence of
reason is a different one.

The fix: keep the base call's sentence in a key of its own beside `why` (two releases, as for any
change of a record's form), and let the question give the verdict's reason and each not-green
reason of the proposal.

Surfaced in the proof of 2026-12-03 (F7a), checked against main at 2c750e697 on 2026-12-05.
