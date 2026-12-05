---
worth: no
where: src/lem/model/asks/unread.py:unread_of
added: 2026-12-05
---
# A fault of an Inbox answer that is not his words names no line and keeps its reply listed

The ask 2 of the task export-notes holds "Which export form?", a question that takes one pick of A
or B. In his Inbox reply msg_7 the owner's answer holds two picks, A and B. `lem ask took
export-notes --inbox msg_7` records nothing and gives in `unread` "the question 'Which export
form?': 2 picks of a question that takes one", with no line of `lem ask took`
(`unread.unread_of` sets no `typed` for a fault that is not his words), and
`skills/lem/harness/claude-code/ask-owner.md` says nothing of such a fault. The reply stays
unhandled while the thread gives that fault, so each later `lem ask show export-notes` lists
msg_7 and each `lem ask took --inbox` gives the same fault again, until the session runs `lem ask
took export-notes --typed B --question 2/1 --reply msg_7`, which no text names.

Seen by the polish pass of task answered-reply-clears (2026-12-05).

Decided against: only an Inbox answer whose picks do not fit the question meets it, and no case of one is known.
