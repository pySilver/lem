---
worth: no
where: src/lem/addons/inbox/body.py:merge
added: 2026-12-11
---
# The owner's merge question names the whole commit in its title and its page by a path in backticks

The owner's Inbox merge question for a task at a tip is titled "Merge SLUG at commit TIP?" with the
whole 40-character commit (`merge`, whose docstring says "Name the full tip"), and its `Attached:`
line names the explainer page by its path in backticks (`framed.named`). Criterion 6 of
`docs/plans/2026-12-09-second-look-opens-with-what-changed.md` asks that his merge question say
the same as the page in plain words, with no code. The reply and `inbox-reply` read the commit of
the question (`skills/lem/stages/land-owner.md`, step 8), so the whole commit serves a reader too.

Decided against: the owner reads past a long commit in a title, and a change has to keep the commit that the reply reads
