---
worth: no
where: src/lem/app/asks/inbox_words.py:limit_of
added: 2026-12-05
---
# A take of one task's Inbox replies reads every task's record

`lem ask took SLUG --inbox REPLY_ID` reads the owner's replies of one task, but the limit of its
list of the project's threads (`inbox_words.limit_of`) reads the record of every task of the
workspace two times: `going` calls `survey.records(state)` for the tasks that did not end, and
`limit_of` calls it again for the records that do not read. Each call reads every `task.json`,
the ended tasks too. The command lists the threads two times (`cli/ask/took.py`, `run`: first
`machine.words_of` through `heard_inbox.from_inbox`, then `took_inbox.took` through
`inbox_thread.read`), so one take reads every record four times. This repository's state held 96
task folders on 2026-12-05 (`ls .lem/state/tasks | wc -l`), so one take of one task's replies
reads 384 records to find one number. `lem ask show` lists them once (`machine.words_of`), and
the owner's "go alone" through `took_inbox.took`.

Seen by the Codex grilling of the task one-question-one-place (2026-12-05), and filed by its sweep.

Decided against: the reads cost time only, at a reply of the owner's and not in a loop, and
nobody saw a slow take
