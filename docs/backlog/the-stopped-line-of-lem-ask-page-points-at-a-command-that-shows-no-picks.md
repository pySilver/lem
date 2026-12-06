---
worth: later
where: src/lem/app/asks/page.py:BY_LEM
added: 2026-12-06
---

# The stopped line of lem ask page points at a command that shows no picks

The owner talks with the session of export-notes-in-order, and a page of its ask with two
questions is open over the session at the Mac. He types "go alone" (or `lem owner busy`). The page
ends `stopped`, and the session says the `say` of `lem ask page`: "The task goes alone, and Lem
took the picks: lem ask show export-notes-in-order." He runs `lem ask show export-notes-in-order`
to see them. It lists each ask with the questions that still wait (`src/lem/app/asks/show.py`,
`listed` keeps only the questions whose state is `open`), the replies, the waits and the effects
due; the two questions "go alone" took are `withdrawn` now, and no decision is listed, so he sees
no pick. The picks are decisions of Lem's, with the why "the task goes alone: ask ID, question N",
in `lem decisions list export-notes-in-order`; a question with no recommended option waits for the
session's own guess in `guesses_due` of `lem task show export-notes-in-order`
(`src/lem/model/asks/guesses.py`), as `skills/lem/harness/claude-code/ask-owner.md` says under
`stopped`.

On the criteria's page the line is false as well: the word takes no pick there
(`src/lem/model/asks/alone_picks.py`), and the criteria go to the approval without him, which logs
"the criteria as written, approved without the owner" (`src/lem/model/criteria/alone_decision.py`).
`tests/unit/asks/test_page_alone.py` asserts the same line (`WENT`) for both pages.
