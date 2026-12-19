---
worth: later
where: src/lem/app/landing/owner_offer.py:check_read
added: 2026-12-19
---
# Lem promises a new review when the same review still counts

The owner gets a merge question. The lead logs a decision after the question goes out.
GitHub refuses the edit of the pull request's text with HTTP 502. The owner picks Merge
before the Inbox refreshes. Lem says his answer was for an older review and tells him to
wait for the question of the newer one. `lem land next fix-the-login` waits for him.

I ran note 11 of the review of PR 446 on Lem 0.4.36 through the commands, with the Inbox
and forge of `tests/unit/landing/test_owner_repair_word.py`. With `fail_edits` set, Merge
and Repair each gave `repair-older-offer`. Once `text_now.edited` sent the text, the same
reply on the same question merged once or started one repair builder, respectively.
The task held one review throughout. Its digest matched the question in both runs.

The same message came after the forge lost the answer to a merge call. An ordinary retry
gave `intent` and asked the owner to check GitHub. With the pull request still open, a
fresh Merge pick on the question and `--checked` with the call's time gave
`repair-older-offer`. A fresh typed answer with that time sent the new call.

`merge_calls.calling` withholds the question while the text waits or a merge call still
needs a check. `check_read` takes the absent question for a change of review. Keep the
check on a changed review. Tell the owner which step waits when the review is the same.
