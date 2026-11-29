---
worth: no
where: src/lem/board/views/merge_state.py:proposal_refusal
added: 2026-11-30
---
# A merge refusal takes the proposed tip when git was not asked

`proposal_refusal` compares the proposal's tip with `seen.head.sha`. When `seen.head` is None and
`seen.unread_tip` is False, which is the case when git was not asked at all (`Ask.git` is None),
it takes the proposed tip itself, so `changed_tip` finds no change, and the panel would offer the
merge of a tip that nobody read. Every page of the board server draws with git (decision 12 of task
board-card-opens-at-once); only the views' unit tests and a page drawn with no page inputs take
that path.

Decided against: no path of the board server reaches it.
