# criteria-note

At interview step 6, read "His words" below. On a restart with `board_answer` in
`lem task show SLUG`, take this whole part, then return to `prompts/session.md`.

**His No on record.** While `board_answer` is present, his No to that question still waits,
even when the hold says "changed from the owner's note" after an earlier No.
Read `SKILL_DIR/stages/interview.md`, step 6. Its first part is done: run no
`--typed` again and log no decision.

**His words.** Use the saved `answer` of `--typed`, or `board_answer` from
`lem task show SLUG`. Its `note` can be just the proof. Start with `context` and
the separate Inbox replies in `other_notes.before` and `.after` around it.
Even an empty `other_notes` says nothing about another source.

Before any rewrite, direction or `--unchanged`, check every source in `recover`
for corrections to this question through the end of the UTC second in the
answer's `at`. Within that second, use the transcript or other evidence to
tell what came before the save. Leave out later messages. If the order is
unclear and would change what you keep, confirm just that point through
`ask-owner`. Use what you already read. For what you lack:

- From `typed_since`, check his typed messages on this question, even before a
  move. Search only that interval in the transcripts of `sessions.jsonl`.
- `pages` and `inbox` name asks in `task.asks` of `task.json`. Take all their
  `pages[].said.notes`. For the Inbox, read the thread (`inbox-reply`) from
  each ask's receipt, even when `lem ask show SLUG` lists no reply. Include
  separate notes. They prove no pick.

On an older record too, match `criteria.question` to the answer's `key`. Without
`recover`, check the same sources from the first ask. Keep only his corrections
to this question, withdrawals too, in his words (HIS NOTE). Take a clarification
he already gave. Never settle a conflict by the order of the sources. If a part
or a source is missing or still unclear, confirm just the gap through `ask-owner` first.
Ask what should change on a bare No only when he gave no correction anywhere.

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
