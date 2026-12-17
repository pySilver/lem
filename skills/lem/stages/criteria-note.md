# criteria-note

Read this part when you are a task's session and `lem task show SLUG` gives `board_answer`
("His No on record" of `prompts/session.md`), before you act on the criteria; after it, go
back to `prompts/session.md`.

**His No on record.** While `board_answer` is present, his No to that question still waits,
even when the hold says "changed from the owner's note" after an earlier No.
Read `SKILL_DIR/stages/interview.md`, step 6. Its first part is done: run no
`--typed` again and log no decision.

**His words.** `board_answer.note` can be just the sentence that proved his No.
Find the newest ask in `task.asks` of `task.json` that reached him with
`criteria.question` equal to `board_answer.key` when you need the source.

- With `board_answer.other_notes` present, read `before`, then `board_answer.context`,
  then `after`. Each list holds separate Inbox replies in order. An empty object
  means there are no other words to read.
- For `board_answer.came` of `page`, take the latest of that ask's `pages` with
  `said` by `ended_at`. Read all its `said.notes`.
- Otherwise, even with `context`, read his messages in the original session or
  Inbox from that ask through `board_answer.at`. Several messages can each hold
  a different part. On an older record too, match the question and quote.
  If you cannot recover the whole correction, confirm it
  through `ask-owner` before you change the draft or the directions.

For a bare No with no other note on the criteria, follow `ask-owner`. Take HIS NOTE
as step 6 says for the rewrite and for `--words` with `--file`.

**The change.** Take step 6 from its second part, even with `criteria-change.md` already
there. For a mockup choice, first check `directions.md` and the outcome and "done when" in
`task.md` against this No. Complete what is missing, each correction or withdrawal once.
Compare the draft with the current `criteria.md`. Reuse it only if the difference is
exactly what his whole note asks for, examples too. If the draft is missing, unchanged
or stale, write it from `criteria.md` with his changes.
Run the third part with that draft. Check in `lem task show SLUG` that this No no longer
waits in `board_answer` before you ask again.

A direction or a question that changes no criterion takes the third part's `--unchanged`
instead. For "No, read them", run `lem criteria skip SLUG no` only while the skip still
stands (`task.criteria.skip` is `yes` in `task.json`), then `--unchanged` and the read.
Ask again as the fourth part says. The new question takes the older one out.
