# Plan: an unsent pick no longer blocks a withdrawal

careful: yes — the owner called it careful (2026-12-18), and it reaches "A decision that is the owner's is taken without him": a replace drops his unsent pick, so a wrong read of "the wait still stands" would drop a merge answer that still counts.

## Acceptance criteria

Size: full, because two paths that withdraw the owner's Inbox questions change, and the rule touches his unsent merge answers.

1. When the board server withdraws a question and Plannotator refuses it because the owner's unsent pick waits on it, Lem replaces the question on purpose, in the form the refusal names, and the question leaves his Inbox with its pick: the merge question `msg_01MA33PEJ7E69D3X2AVBM7PFD5/q-55a24737` with his unsent "Merge" is replaced as `msg_01MA33PEJ7E69D3X2AVBM7PFD5/q-55a24737@1`, and the server sends nothing more for it.
   1. The owner picks "Merge" on the merge question of keep-reasons-through-compaction, and does not send it.
   2. The task merges as pull request 419, and its merge question no longer waits.
   3. The board server withdraws the question, and Plannotator refuses for the unsent pick.
   4. Lem replaces the question with `q-55a24737@1`, and the question leaves his Inbox.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_unsent_pick_server.py::test_criterion_1_a_merged_tasks_question_with_his_unsent_merge_is_replaced_on_purpose` in `tests/unit/asks/test_unsent_pick_server.py`, `tests/fakes/plannotator.py`, `tests/fakes/inbox.py`
2. After such a replace, the board shows no error for that question: no `invalid_supersedes` line on the workspace, and no problem in the server's Inbox record, at the next look and after it.
   - no test: the board's error line is the server's record of a look, which no topic of `flow.topics` names; the change keeps no answer of the owner's and makes no merge. No picture: the error line shows on the board's workspace page only after a real refusal for the owner's unsent pick, which only he can make in his Inbox, and the landing's sandbox binds no local port for the board server. The code that does it: `src/lem/addons/inbox/unsent.py` `ended` returns True with no `delivery.problem` after the replace's receipt, `Delivery.run` then saves its problem as None, and the entry leaves the record, so the next look makes no call for it.
3. A new question for the same wait goes out once the old one is replaced: when the merge question of task A at commit `c7c24ca` is replaced and a merge question of task A at commit `b5226e9` waits, the new one reaches his Inbox at the server's next look.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_unsent_pick_server.py::test_criterion_3_the_merge_question_at_the_new_commit_goes_once_the_old_one_is_replaced` in `tests/unit/asks/test_unsent_pick_server.py`, `tests/fakes/plannotator.py`, `tests/fakes/inbox.py`
4. A task's own ask that its session withdraws, to put it again with new words, takes the same rule: ask `q1` of task B, with his unsent pick "Build", is replaced on purpose when Plannotator refuses its withdrawal, and its new ask `q2` reaches his Inbox.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_unsent_pick_task.py::test_criterion_4_an_ask_withdrawn_with_his_unsent_pick_is_replaced_and_its_new_ask_goes` in `tests/unit/asks/test_unsent_pick_task.py`, `tests/fakes/plannotator.py`
5. Any other refusal of a withdrawal stays as today: the board shows its error, and the server tries again at its next look. A refusal "idempotency_key_reused" shows on the board as it does now.
   - no test: it keeps today's behavior for every other refusal, so no test can fail on the base commit (rule 5 of "The rules of a test"); the reader gives None for any text with no pick sentence (decision 13). No picture: the board shows the same error line on the base and on the branch, since `src/lem/addons/inbox/unsent.py` `ended` calls `delivery.problem` with the refusal's words when `unsent_picks.read` gives None, as the base's withdrawal does, and the landing's sandbox binds no local port for the board server.
6. A question whose wait still stands is never replaced, and keeps his unsent pick: his merge question of task C at commit `d41e0a2`, whose base moved, stays in his Inbox with his pick "Merge".
   - no test: it keeps today's behavior: the base replaces no question, so a test of the keep passes on the base commit too (rules 1 and 5 of "The rules of a test"). It reaches "A decision that is the owner's is taken without him", and the case `test_a_question_whose_wait_still_stands_keeps_his_pick_and_is_tried_no_more` in `tests/unit/asks/test_unsent_pick_server.py` holds it on the branch: a replace of a wait that stands fails its check that the question stays `picked` with "Merge". That case also holds the rule of `Entry.held`, which the base lacks and no criterion's words name: the server tries a kept question no more, and a conflict's note goes once under it (decision 10). No picture: what he sees is his own Plannotator Inbox with an unsent pick, which only he can make, and the landing's sandbox binds no local port; the question with his pick is the same on the base and on the branch, and that case checks the conflict's note under it in the fake's thread.

## How it works

```mermaid
flowchart TD
  A["Lem withdraws a question"] --> B{"Plannotator refuses?"}
  B -->|"no"| C["The question leaves his Inbox"]
  B -->|"no open question"| C
  B -->|"an unsent pick waits"| D["Lem replaces it on purpose"]
  D --> C
  B -->|"another refusal"| E["The board shows the error, as today"]
  C --> F["A new question for the same wait can go"]
```


## The refusal Lem reads

The refusal, as Plannotator 0.29.42 writes it (its `planSupersede`, read in the installed binary on
2026-12-18), gives one sentence for each picked question of a ref, and ends the whole send:

```
invalid_supersedes: supersedes MSG: the person has picked "Merge" on MSG/q-55a24737 and it may
still be sent, so it was not replaced. Send what you meant to add as a reply in this thread
instead: reply_to MSG, without supersedes. Only if your work changed the question so that pick no
longer fits, replace it on purpose with supersedes ["MSG/q-55a24737@1"]. Nothing was sent. Open
questions in this thread: ...
```

A ref with `@N` passes the pick check when `N` is the question's revision now. When the revision
moved since (a pick, a send, a clear, a read, a close), Plannotator refuses it before it looks at
the question's state: `supersedes MSG/KEY@N: ... since you asked, so it was not replaced (that could
lose an answer)`. That refusal ends the send too, and a later try with the same `@N` gets it again.
A plain ref that names a question no longer open, or a whole-message ref whose message has no open
question, is skipped and the send goes.

## Rules and their places

- **When Plannotator refuses a withdrawal for an unsent pick, Lem sends it once more with each
  picked question named by the `MESSAGE/KEY@N` id the refusal gives, under an idempotency key of
  its own, unless the server's wait still stands.** Search: `supersedes`, `withdraw`, `withdrawal`,
  `answered(`, `invalid_supersedes`, one layer up (the callers of `Delivery.withdraw`:
  `effects.ordered` for `Act.withdraw`, which calls it with no `attempt`, and `effects.recovered`
  for `Act.recover`; the callers of `due.run` and `due.withdrew`: `lem ask took`, `ask show`,
  `criteria approve`, `change --typed`, `app/asks/send.py` `sent`, `addons/inbox/asks.py`,
  `addons/inbox/moves.py`), and one layer down (the producers of a `Due`'s refs:
  `model/asks/owed.py` `supersedes_of`, which `withdrawal` and `settled` call (`settled` from
  `app/asks/close.py` `closing`, the full close of decision 9), and each caller of
  `owed.withdrawal`: `answer_owes.withdrawal_of`, which `typed_reply.taken` reaches,
  `moved_receipt.taken_owed` and `closed_owed`, and `held.released`; each passes only the
  numbers of the questions it ended; the two routes a refusal's words take: the session's,
  `adapters/plannotator_run.py` `refused`, and the server's, `addons/inbox/client.py` `receipt`
  through `addons/inbox/asks_port.py` `ServerInbox.send`, which keeps them whole). Places:
  - `src/lem/model/asks/unsent_picks.py` (new), the one reader of the refusal: the ids to send
    again, or None for any other refusal. Task 1.
  - `src/lem/addons/inbox/delivery.py` `Delivery.withdraw`, which calls `src/lem/addons/inbox/unsent.py`
    (the steps of the refusal, built in task 1), and `payload.py` for the replace's
    payload and key. Task 1.
  - `src/lem/adapters/plannotator_run.py` `REFUSED`: the refusal's words keep every line (question
    6). Task 2.
  - `src/lem/app/asks/due.py` `run` and `withdrew`, for a `Due` whose every ref names one
    question, or whose whole-message ref belongs to an ask the task's record ended whole
    (question 2, decision 9), with the replace written into the `Due` before its send, and the
    `Due` back at its first refs and key when Plannotator refuses the replace "since you asked"
    (question 7, decision 11). Task 2.
  - `tests/fakes/plannotator.py` `posted` and `withdrawn`, with the words of 0.29.42: the fake
    refuses a plain ref to a picked question; takes a `@N` ref at the question's revision and
    refuses one whose revision moved, "since you asked, so it was not replaced"; skips a
    `MESSAGE/KEY` ref to a closed question, and a whole-message ref whose message has no open
    question, and sends; and gives the first message back for a key it stored. The `Replaces:`
    lines of a body keep their rule (`tests/unit/addons/flow/test_review_picks.py:269`). Tasks 1
    and 2.
- **The server's wait still stands only when the look holds a wait of the entry's key that
  equals the entry's wait in every field but `session`, or, for a merge question whose pull
  request now conflicts, in every field but `session`, `asks` and `review_digest`** (question 4;
  question 8, decision 10). A conflict at the same commit makes the merge wait a note
  (`merges.review_of` gives None on `row.conflict`, `source.wait_of` then `asks=False`,
  `session=None`) with the same key, kind, task, `since` and `tip`: the merge still waits, as the
  approval page's card O1 told the owner for criterion 6. A new `since` (another hold under the
  same key `held:SLUG`, `model/owner/held.py` `key_of`), a new review with no conflict, a new
  tip (criterion 3), a new plan summary, a new stop round, or no wait at all (criterion 1) ends
  it: the question's words or its act changed. Places: `Delivery.withdraw`, with the look it has.
  Task 1.
- **When a pick keeps a merge question on a conflict, the conflict's note goes once in the same
  thread, under the question, with no `supersedes`** (question 8, decision 10). It goes in the
  same call that writes `Entry.held`, under the key `ENTRY_KEY-held-` plus a short digest of the
  held wait, so a lost receipt gives the first message back and a later held wait gets its own;
  `held` then holds the note's wait, so the next look sends nothing more. Places:
  `Delivery.withdraw`, `payload.py`, with `Delivery.prepare` for the note's words
  (`note.merge_note`). Task 1. `docs/merge.md`, "If the merge stops": the line "A conflict. An
  Inbox note replaces the merge question." gains the case of an unsent answer. Task 3.
- **A question that a pick keeps on a wait that still stands keeps its own wait, and the look's
  wait goes into the new key `Entry.held`** (question 3). `rules.action` keeps an entry whose
  `held` equals the look's wait of its key, before `same`; any other look's wait withdraws it as
  today. `replies.gone` still reads `entry.wait.session`, so his reply to the kept question, which
  Plannotator brings to the session it went as, wakes the live session. Places:
  `src/lem/addons/inbox/records.py` `Entry`, `src/lem/addons/inbox/rules.py` `action`,
  `Delivery.withdraw`; consumers read, not changed: `replies.gone`, `rules.same`,
  `Delivery.new`. Task 1.

## Tasks

1. **The server's withdrawal takes the pick refusal.** Serves criteria 1, 2, 3, 5 and 6. Files:
   `src/lem/model/asks/unsent_picks.py` (new), `src/lem/addons/inbox/delivery.py`,
   `src/lem/addons/inbox/payload.py`, `src/lem/addons/inbox/records.py`,
   `src/lem/addons/inbox/rules.py`, `tests/fakes/plannotator.py`. Tests first: each criterion's
   case is a look and a refusal of the fake Inbox, which a red test states before the code.
   - The reader takes the refusal's text (whatever comes before it: the server's `Refusal.why`
     and the asks' `Refusal` string differ, `adapters/plannotator_run.py:117-127`) and gives the
     refs to send again: each ref of the first send whose questions the refusal names a pick for,
     changed to the `@N` ids it gives; each other ref as it was. It reads the ids from each list
     after `replace it on purpose with supersedes `, as JSON, never from the quoted pick, whose
     text is the owner's and may hold any words or lines. It gives None when the text holds no
     sentence "has picked ... may still be sent", or a pick sentence whose id it cannot read
     (the one failure of `task.md`: that stays an error, as today).
   - `Delivery.withdraw`, on a refusal: `payload.answered` first, as today; then the reader. With
     ids and a wait that no longer stands, send the replace: the same body, `reply_to` and thread,
     `supersedes` the reader's refs, the key `ENTRY_KEY-withdrawn-` plus a short digest of those
     refs (a second pick refusal at another revision gets another key, so Plannotator never
     answers `idempotency_key_reused`). Its receipt ends the entry as a withdrawal does today
     (`carried`, `update(entry, None)`), with no problem. A refusal of the replace, a lost reply
     too, is caught in `withdraw` and is a problem, as today: `effects.ordered` calls `withdraw`
     with no `attempt`. The server keeps no replace: each look sends the first withdrawal, and
     builds the replace again from the refusal it gets. So a replace refused "since you asked"
     needs no undo here: the next look's withdrawal gets a fresh pick refusal (a new `@M`, a new
     key), or goes through. After a lost receipt of a replace that went through, the next look's
     withdrawal under `ENTRY_KEY-withdrawn` finds its question replaced, so Plannotator skips the
     ref and posts it: the thread gets a second withdrawal message, and the entry leaves. Every
     option of question 7 left the server so (decision 11); it costs one message, after a lost
     reply only.
   - With ids and a wait that still stands, send nothing more and keep the question and his pick
     in his Inbox: the entry keeps its own wait, and the look's wait of that key goes into
     `Entry.held` (`update(entry, replace(entry, held=wait))`). `rules.action` returns `keep` for
     an entry whose `held` equals the look's wait of its key, so the next look does not withdraw
     it again; a look whose wait differs from `held` (a new tip, the end of the task) withdraws
     it, and the pick refusal then finds a wait that no longer stands. No problem. `held` is a
     new key with the default None beside the old ones (the two-release rule): the release
     before reads past it (`records/base.py` `Frozen` forbids no unknown key) and, writing the
     entry back without it, withdraws again and shows the refusal as today. Its test reads a
     record of the old form, and finds each old key in one the new code writes.
   - A merge question kept on a conflict (the look's wait of its key has `asks` False and the
     entry's `tip`): in the same call that writes `held`, send the conflict's note
     (`Delivery.prepare` of the look's wait, `note.merge_note`) as a reply in the thread with no
     `supersedes`, under the key `ENTRY_KEY-held-` plus a short digest of the held wait. A refusal
     of it, a lost reply too, is a problem, and `held` is not written, so the next look tries the
     withdrawal and then the note again. When the conflict's resolution makes a new commit, the
     look's wait differs from `held`, and the question is replaced as any other whose wait ended.
     Its test: the case of criterion 6's kept question with a conflict, the question kept with the pick and one note
     under it, at the next look and after it (question 8, decision 10).
   - Server messages carry one question each (`payload.asked`); the builder checks it, and when a
     message can carry two, the replace names the other open question of that message too.
2. **A task's own withdrawal takes the pick refusal.** Serves criterion 4, and criterion 5 for
   this path. Files: `src/lem/app/asks/due.py`, `src/lem/adapters/plannotator_run.py`. Tests
   first, as task 1.
   - `REFUSED` in `adapters/plannotator_run.py` reads its `said` over every line (`re.DOTALL`),
     so a pick whose text holds a line break keeps the ids after it (question 6).
   - In `run` and in `withdrew`, a `Refusal` that the reader of task 1 reads, on a `Due` whose
     every ref names one question (`MESSAGE/KEY`), gives one more send of the same `Due` with the
     reader's refs in `supersedes` and the key `DUE_KEY-` plus the same digest. Those refs name
     only questions the task's record ended (each caller of `owed.withdrawal` passes the numbers
     of the questions it ended), so the replace drops no pick of a question that still waits. A `Due`
     with a whole-message ref (an ask whose keys Lem could not bind, `owed.supersedes_of`,
     `send.keys_differ`) is replaced only when the task's record has ended every question of its
     ask (a full close, `close.closing`): its replace names each `@N` id the refusal gives and each
     other open question of that message that the refusal's "Open questions in this thread" lists,
     so no question of the message stays open. With a question of the ask still waiting in the
     record (a partial answer), its pick refusal fails as today (decision 9, by the gate, on
     question 2).
   - Before the replace's send, the `Due` in the task's record takes the replace's refs and key,
     in a write of its own (`lem.app.decisions.writing.updated`), as the server writes a payload
     before any call sends it: a run after a lost receipt sends the replace again under its key,
     and Plannotator gives the first message back (question 7). Its receipt clears that `Due`. A
     refusal of the replace fails that run as today (`ASK: EFFECT: WHY`), and the `Due` stays due.
     When the refusal's words hold "since you asked, so it was not replaced" (the question's
     revision moved before the replace went), the `Due` goes back to its first refs and key in
     one more write: each ref loses its `@N`, and the key loses the replace's `-DIGEST` (a hex
     digest, with no `-` in it). For a whole-message `Due` of decision 9, the refs it goes back to
     are the plain `MESSAGE/KEY` refs of its message. The next run then gets a fresh pick refusal
     and a fresh replace, or goes through: a ref to a question the owner sent or cleared is skipped,
     and the withdrawal posts. With the replace's `@N` kept, every later run gets the same refusal,
     and each `lem ask took` of the task stops with `ask-effect-due` for ever (question 7, decision
     11, by the dialectic). Any other refusal of the replace leaves the replace's refs in place.
     The form of the `Due` does not change. It has no test of its own: its case went on the
     owner's decision 20 (`## The bar`).
   - No wait test here: every withdrawal of this path ends the questions it names (an answer typed
     in the session, a new ask with new words), so criterion 6 does not reach it.
3. **The guide says what happens to a merge question with an unsent answer on a conflict.** The
   writer's task. Serves criterion 6. File: `docs/merge.md`, "If the merge stops", the line "A
   conflict. An Inbox note replaces the merge question.": when you tapped an answer on the merge
   question and did not send it, the question stays with your answer, and the note comes under
   it. In ASD-STE100, in the page's voice (question 8, decision 10).

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.3 Astra at high (its pane's status line; the
seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`), the one reviewer that sat; and
the defender, Claude Code, Opus 5.5 at high (its pane's status line). Two families. Six turns,
seven questions, no question 1: both paragraphs of the say-back agreed with the criteria and the
code.

The list, as the reviewer gave it:

2. **Task 2 assumes every question a withdrawal names has ended.** A whole-message ref (an ask
   whose keys Lem could not bind, `owed.supersedes_of`) names questions that may still wait.
   Repaired in 08cb929e7: task 2 replaces only a `Due` whose every ref names one question. It held
   at the cause: a full close of such an ask, every question ended, still fails for ever on a
   readable `@1` refusal; an arrow-only question block passes `send.checked` and the installed
   parser reads it as a recommendation, and the server sends a stored ask while the session is
   down (`app/asks/carried.py`), so the owner can pick before the close. The defender's
   refutation on realism did not close it. A design choice: the restriction to bound refs, which
   protects a live sibling question (cite: `owed.supersedes_of` names the whole message when no
   key is bound), against the replace of a whole-message ref when the task's record ended every
   question (cite: the reviewer's run of `made.received` and `close.closing`). Plan step 5 took
   it: decision 9, by the gate (checkable: `task.md`'s one failure and criteria 4 and 6), the
   replace of a whole-message ref when the record ended every question of its ask, naming each
   other open question of the message.
3. **Task 1 wrote the look's new wait over a kept question's wait.** Then `replies.gone` no longer
   wakes the live session, and a conflict's note-wait makes `rules.action` forget a question that
   still holds his pick. Repaired in 08cb929e7, root: the entry keeps its own wait and the look's
   wait goes into the new key `Entry.held`. Closed, at the cause; the reviewer reads the equality
   test as needing a held wait that exists (None never matches an absent wait). Settled by the
   two, not checked by the review.
4. **The rule of a wait that still stands ignored `since`, the review and `asks`.** Another hold
   under `held:SLUG` keeps an obsolete question and stops the new one. Repaired in 08cb929e7,
   root: a wait stands only when every field but its session is the same. Closed, at the cause.
   Settled by the two, not checked by the review.
5. **A read error of `plan-summary.md` gives a None digest and drops a pick.** Refuted:
   `plan_summary.kept` writes it whole through `files.write_whole` (`src/lem/kernel/files.py:74`),
   and `documents.read` gives None only on an OSError or UnicodeError. Closed. Settled by the two,
   not checked by the review.
6. **The session's route cuts a multiline pick.** `REFUSED` in `adapters/plannotator_run.py` stops
   at the first line. Repaired in 08cb929e7: `re.DOTALL`, and the reader reads the ids from the
   JSON lists, never from the quoted pick. Closed, at the cause. Settled by the two, not checked
   by the review.
7. **A retry after a lost receipt sends the withdrawal twice.** Repaired in 08cb929e7, root: the
   task's `Due` takes the replace's refs and key before its send. It held at the cause: in the
   installed Plannotator (`planSupersede`), a whole-message ref with no open question is a skip
   and the message posts, so the server's first withdrawal, sent again after a lost receipt of
   the replace, posts a second message (the repair's line on `payload.answered` and the fake's
   rule are wrong); and on the task path a saved `@N` goes stale when the question's revision
   moves, and the `Due` never gets a fresh suggestion. The defender had no refutation. A design
   choice: the repaired plan (write-ahead on the task path, the server's replace under its own
   key) against those two failures. Plan step 5 took it: decision 11, by the dialectic (the
   panel 4 of 4 for C, no break found), the write-ahead kept and the `Due` back at its first
   refs and key on a "since you asked" refusal; the server's second message after a lost reply
   stays, the same in every option, and task 1's line on it is now true.
8. **The plan's decision says the guides omit withdrawals**, while `docs/merge.md`, "If the merge
   stops", says "An Inbox note replaces the merge question". Under the repair of question 4, a
   conflict's new `asks` ends the wait, so the guide stays true: closed for the guide. What the
   owner sees on a conflict while his pick waits (criterion 6's "whose base moved" against that
   line of the guide) went up the ladder: decision 10, the lead's pick, unsettled (the panel split
   3 to 1, the dialectic confirmed a break of the other side, the experts split), the question
   kept with his pick on a conflict and the conflict's note under it, and task 3 for the guide.

Mechanisms a repair added: the key `Entry.held` (question 3), on the decision "a question kept
for a pick keeps the question", which rests on criterion 6; the reviewer's word: at the cause.
Mechanisms a ladder pick added, not argued with the reviewer: the conflict's note under a kept
merge question, under its own key (decision 10); the `Due`'s return to its first refs and key
(decision 11).

Raised, not argued: none. Refused as unpriced: none.

What changed in the plan, by question and by task: task 1 takes `records.py` and `rules.py` and
the key `Entry.held` (3), the narrower rule of a wait that stands (4), and the catch of the
replace's failure in `withdraw` (7); task 2 takes `adapters/plannotator_run.py` (6), the
restriction to bound refs (2) and the write-ahead of the replace into the `Due` (7); `## Rules
and their places` names the producers of a `Due`'s refs, the two routes of a refusal's words,
`app/asks/send.py` `sent` and the fake (2, 6, 7); `## Decisions` gains the rules of 3, 4 and 7
and the line on `docs/merge.md` (8). From the ladder: task 2's replace of a whole-message ref
after a full close (decision 9); the stands rule's case of a conflict, task 1's conflict note
and task 3 (decision 10); task 2's return to the first refs and key, task 1's line on a lost
receipt, the fake's rules and `## The refusal Lem reads` (decision 11).

## Decisions

- The replace keeps the withdrawal's words (`REPLACED` or `WITHDRAWN`, the `Due`'s body). Rests on:
  the owner's pick "Replace it on purpose" names the act, not new words.
- The review's message (`src/lem/addons/proposals/review_message.py`) keeps today's behavior. Rests
  on: the owner's "Both paths" answered a question that named the board server's path and
  `due.py`, and criterion 5 keeps every other refusal as today.
- A wait that still stands is one whose every field but its session is the same, or, for a merge
  question whose pull request now conflicts, every field but its session, `asks` and review
  (question 4; question 8, decision 10). Rests on: criterion 6 keeps a question whose wait still
  stands, and the approval page's card O1 told the owner that a conflict is such a case; a new
  `since`, a new review with no conflict, a new tip, summary or stop round changes the question's
  words or its act, so his pick no longer fits it.
- A merge question kept on a conflict gets the conflict's note once under it (question 8,
  decision 10, unsettled: the experts split). Rests on: the owner's approval of criterion 6 with
  card O1; the developer persona's "I don't like a page that hides a fact I would want before I
  send". Against it: criterion 8 of `docs/plans/2026-12-03-owner-merge-keeps-row-on-moved-base.md`
  and `docs/merge.md` put the note in place of the question.
- A question kept for a pick keeps its own wait and records the look's wait in `Entry.held`
  (question 3). Rests on: criterion 6 keeps the question and his pick; without a record of the
  look's wait, each look withdraws again, which is the defect of this task; and with the look's
  wait written over the entry's, his reply wakes no live session (`replies.gone`) and a note-wait
  makes `rules.action` forget a question that still holds his pick.
- A task's replace is written into its `Due` before its send, and the `Due` goes back to its first
  refs and key when Plannotator refuses the replace "since you asked" (question 7, decision 11, by
  the dialectic). Rests on: the server's rule that a payload is kept before any call can send it
  (`delivery.py`'s docstring); Plannotator 0.29.42 refuses a moved `@N` whatever the question's
  state, and gives a fresh `@N` only to a plain ref; the four personas' pick, against a task
  stuck for ever (A) and a doubled close message (B).
- A task's withdrawal of a whole-message ref is replaced only when the task's record ended every
  question of its ask (question 2, decision 9, by the gate). Rests on: `task.md`'s one failure
  and criteria 4 and 6: a full close must end, and a question that still waits keeps its pick.
- One documentation task, task 3: `docs/merge.md`, "If the merge stops", says "An Inbox note
  replaces the merge question" on a conflict, which decision 10 makes false for a question with
  an unsent answer. The module docstrings change with the code.

## The bar

- tests/unit/asks/test_unsent_pick_task.py: 3 tests removed, the owner's decision 20 ("Remove 3,
  raise by 5"): `test_criterion_4_a_replace_his_new_pick_outran_waits_at_its_first_refs_and_goes_next`,
  `test_criterion_4_a_whole_message_closed_whole_is_replaced_with_each_question_that_waits` and
  `test_criterion_4_a_refusal_keeps_every_line_of_a_pick_with_a_line_break`, with the helpers only
  they used (`PickedAgain`, `PARK`). Each catches only a loud break: a stale `@N`, a whole-message
  replace that does not go, or a pick cut at its line break leaves the withdrawal due, and the
  session's `lem ask close` or `lem ask took` refuses with `ask-effect-due`. Criterion 4 keeps its
  first test.
- tests/budget.py: `BUDGET` from 1,176 to 1,181, the owner's decision 20 ("Remove 3, raise by
  5"): the branch's other five new tests guard a silent drop of his unsent Merge pick or the
  two-release rule.

## What it will not verify

- The real Plannotator: the tests run against the fake, which tasks 1 and 2 make refuse a plain
  ref to a picked question in `supersedes` with the words of 0.29.42 above. The fake's
  `Replaces:` lines keep their rule (`tests/unit/addons/flow/test_review_picks.py:269`), as the
  review's message is outside this task.
- A late send of a pick after its question was replaced: Plannotator never sends a pick on a
  replaced question (`plannotator inbox --help`, "A pick on a replaced question is never sent").
