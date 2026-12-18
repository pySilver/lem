# Plan: an unsent pick no longer blocks a withdrawal

careful: yes — the owner called it careful (2026-12-18), and it reaches "A decision that is the owner's is taken without him": a replace drops his unsent pick, so a wrong read of "the wait still stands" would drop a merge answer that still counts.

## Acceptance criteria

Size: full, because two paths that withdraw the owner's Inbox questions change, and the rule touches his unsent merge answers.

1. When the board server withdraws a question and Plannotator refuses it because the owner's unsent pick waits on it, Lem replaces the question on purpose, in the form the refusal names, and the question leaves his Inbox with its pick: the merge question `msg_01MA33PEJ7E69D3X2AVBM7PFD5/q-55a24737` with his unsent "Merge" is replaced as `msg_01MA33PEJ7E69D3X2AVBM7PFD5/q-55a24737@1`, and the server sends nothing more for it.
   1. The owner picks "Merge" on the merge question of keep-reasons-through-compaction, and does not send it.
   2. The task merges as pull request 419, and its merge question no longer waits.
   3. The board server withdraws the question, and Plannotator refuses for the unsent pick.
   4. Lem replaces the question with `q-55a24737@1`, and the question leaves his Inbox.
2. After such a replace, the board shows no error for that question: no `invalid_supersedes` line on the workspace, and no problem in the server's Inbox record, at the next look and after it.
3. A new question for the same wait goes out once the old one is replaced: when the merge question of task A at commit `c7c24ca` is replaced and a merge question of task A at commit `b5226e9` waits, the new one reaches his Inbox at the server's next look.
4. A task's own ask that its session withdraws, to put it again with new words, takes the same rule: ask `q1` of task B, with his unsent pick "Build", is replaced on purpose when Plannotator refuses its withdrawal, and its new ask `q2` reaches his Inbox.
5. Any other refusal of a withdrawal stays as today: the board shows its error, and the server tries again at its next look. A refusal "idempotency_key_reused" shows on the board as it does now.
6. A question whose wait still stands is never replaced, and keeps his unsent pick: his merge question of task C at commit `d41e0a2`, whose base moved, stays in his Inbox with his pick "Merge".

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

A ref with `@N` passes the pick check when `N` is the question's revision now; when the question
changed since, Plannotator refuses it with "it has changed since you asked", which is another
refusal (criterion 5). A ref that names a question no longer open is skipped and the send goes.

## Rules and their places

- **When Plannotator refuses a withdrawal for an unsent pick, Lem sends it once more with each
  picked question named by the `MESSAGE/KEY@N` id the refusal gives, under an idempotency key of
  its own, unless the server's wait still stands.** Search: `supersedes`, `withdraw`, `withdrawal`,
  `answered(`, `invalid_supersedes`, one layer up (the callers of `Delivery.withdraw`:
  `effects.attempt` for `Act.withdraw` and `Act.recover`; the callers of `due.run` and
  `due.withdrew`: `lem ask took`, `ask show`, `criteria approve`, `change --typed`,
  `addons/inbox/asks.py`, `addons/inbox/moves.py`). Places:
  - `src/lem/model/asks/unsent_picks.py` (new), the one reader of the refusal: the ids to send
    again, or None for any other refusal. Task 1.
  - `src/lem/addons/inbox/delivery.py` `Delivery.withdraw`, and `payload.py` for the replace's
    payload and key. Task 1.
  - `src/lem/app/asks/due.py` `run` and `withdrew`. Task 2.
- **The server's wait still stands when the look holds a wait of the entry's key with the same
  `tip`, `summary_digest` and `stop_round`.** A change of session, of the merge agent's review, of
  `since` or of `asks` (a conflict makes the merge wait a note: `merges.review_of`) leaves it
  standing; a new tip (criterion 3), a new plan summary, a new stop round, or no wait at all
  (criterion 1) ends it. Place: `Delivery.withdraw`, with the look it has. Task 1.

## Tasks

1. **The server's withdrawal takes the pick refusal.** Serves criteria 1, 2, 3, 5 and 6. Files:
   `src/lem/model/asks/unsent_picks.py` (new), `src/lem/addons/inbox/delivery.py`,
   `src/lem/addons/inbox/payload.py`. Tests first: each criterion's case is a look and a refusal of
   the fake Inbox, which a red test states before the code.
   - The reader takes the refusal's text (whatever comes before it: the server's `Refusal.why`
     and the asks' `Refusal` string differ, `adapters/plannotator_run.py:117-127`) and gives the
     refs to send again: each ref of the first send whose questions the refusal names a pick for,
     changed to the `@N` ids it gives; each other ref as it was. It gives None when the text holds
     no sentence "has picked ... may still be sent", or a pick sentence whose id it cannot read
     (the one failure of `task.md`: that stays an error, as today).
   - `Delivery.withdraw`, on a refusal: `payload.answered` first, as today; then the reader. With
     ids and a wait that no longer stands, send the replace: the same body, `reply_to` and thread,
     `supersedes` the reader's refs, the key `ENTRY_KEY-withdrawn-` plus a short digest of those
     refs (a second pick refusal at another revision gets another key, so Plannotator never
     answers `idempotency_key_reused`). Its receipt ends the entry as a withdrawal does today
     (`carried`, `update(entry, None)`), with no problem. A refusal of the replace is a problem,
     as today.
   - With ids and a wait that still stands, send nothing more: keep the question and his pick in
     his Inbox, and write the look's wait of that key into the entry (`update(entry, replace(entry,
     wait=wait))`), so that the next look finds it the same and does not withdraw it again. No
     problem. The record's form does not change.
   - Server messages carry one question each (`payload.asked`); the builder checks it, and when a
     message can carry two, the replace names the other open question of that message too.
2. **A task's own withdrawal takes the pick refusal.** Serves criterion 4, and criterion 5 for
   this path. File: `src/lem/app/asks/due.py`. Tests first, as task 1.
   - In `run` and in `withdrew`, a `Refusal` that the reader of task 1 reads gives one more send of
     the same `Due` with the reader's refs in `supersedes` and the key `DUE_KEY-` plus the same
     digest; its receipt clears the `Due` as today. Any other refusal, and a refusal of the
     replace, fails as today (`ASK: EFFECT: WHY`), and stays due.
   - The `Due` in the task's record keeps its first refs and key: a run after a lost receipt sends
     the first message again, which Plannotator now skips (the question is no longer open) or
     refuses for the pick again, which gives the same replace and key.
   - No wait test here: every withdrawal of this path ends the question it names (an answer typed
     in the session, a new ask with new words), so criterion 6 does not reach it.

## Decisions

- The replace keeps the withdrawal's words (`REPLACED` or `WITHDRAWN`, the `Due`'s body). Rests on:
  the owner's pick "Replace it on purpose" names the act, not new words.
- The review's message (`src/lem/addons/proposals/review_message.py`) keeps today's behavior. Rests
  on: the owner's "Both paths" answered a question that named the board server's path and
  `due.py`, and criterion 5 keeps every other refusal as today.
- A wait that still stands takes the new wait into its entry and sends nothing. Rests on: criterion
  6 keeps the question and his pick; without the new wait in the entry, each look withdraws again,
  which is the defect of this task.
- No documentation task: the guides do not describe the Inbox's withdrawals (the polish pass
  checks). The module docstrings change with the code.

## What it will not verify

- The real Plannotator: the tests run against the fake, which task 1's tester makes refuse a plain
  ref to a picked question in `supersedes` with the words of 0.29.42 above. The fake's `Replaces:`
  lines keep their rule (`tests/unit/addons/flow/test_review_picks.py:269`), as the review's
  message is outside this task.
- A late send of a pick after its question was replaced: Plannotator never sends a pick on a
  replaced question (`plannotator inbox --help`, "A pick on a replaced question is never sent").
