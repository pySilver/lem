---
worth: no
where: src/lem/app/asks/criteria_read.py:answer_of
added: 2026-12-04
---
# The note of his words on the criteria's Inbox question names lem ask took --typed, which the criteria's ask refuses

The owner answers the criteria's question in his Inbox with the words "keep the export in UTF-8"
and picks neither Yes nor No. `lem ask took SLUG --inbox REPLY_ID` reads the answer through
`criteria_read.answer_of`, which turns `unread.fault_of` into a note for the session: "the
question 'Approve the criteria of SLUG?': his words 'keep the export in UTF-8' name no option of
it, and he picked none; the session reads them and takes them with lem ask took --typed". The
session runs `lem ask took SLUG --typed ... --question ASK/1`, and `took_typed.criteria_refused`
refuses it with `criteria-answer`, whose fix names `lem criteria approve` and `lem criteria change
--typed`. The note names a command that the criteria's ask never takes, so the session spends one
refused command before it reaches the right one. The same tail stood on the note for his words
under "Other" before this change.

Decided against: the refusal names the right commands, and the criteria's rule printed beside the note says how to read it, so no answer of his is lost.
