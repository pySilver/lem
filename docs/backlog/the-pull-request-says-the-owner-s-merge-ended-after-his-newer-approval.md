---
worth: no
where: src/lem/app/landing/pr_head.py:carried
added: 2026-12-01
---
# The pull request says the owner's merge ended after his newer approval

Pull request 123 is proposed again on a moved base, and the proposal ends the owner's older
approval: `pr_head.carried` writes "The owner's merge does not stand: ..." into the head of the
pull request's text. The owner then approves 123 again, and his new `Standing` holds the front of
the merge line (`merge_approval.stands`). The head of the pull request still says "The owner's
merge does not stand: ..." until the next proposal writes the head again, so a reader of the pull request on
GitHub sees an ended approval while the board server merges with his standing one.
Decided against: the owner gave the newer approval himself, the board shows it, and the line is right again at the next proposal
