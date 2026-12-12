---
worth: no
where: src/lem/app/landing/explainer_held.py:verdict_left
added: 2026-12-12
---
# The explainer check passes a page that holds a second verdict beside Lem's

`lem land explainer --made` checks with `verdict_left` only that each of Lem's lines (the verdict,
`Not green:` with each reason, and the checks line) is in both drafts. A page that holds Lem's line
`Not green: the review gave no usable answer` word for word, and also a word `Green.` written
elsewhere on the page, passes the check, and the owner reads two verdicts. The fast track's early
page drafts the page before the verdict exists (first-read-starts-with-the-checks), so its draft is
one more place such a word could come from; the prompts of the draft and of the page forbid it.
Decided against: no page with a second verdict has been seen, and the prompts of both builders forbid one
