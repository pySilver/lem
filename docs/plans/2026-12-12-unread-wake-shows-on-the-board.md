# An unread wake of the plan limit shows on the board

careful: no, because the change is the words of one chip on a task's card and header, and one read of a pane's mailbox that the board already makes for other wakes; no topic of `flow.topics` is in reach: no pull request, merge, record, decision, setting, hook or developer's file changes.

## Acceptance criteria

Size: full, because the session list, the board's model of a session, the chip and a page of the docs change.

1. While the wake message that Lem sent to a task's session after the plan limit still waits in that session's mailbox, the task's card and its header say "wake unread" with the session's name, show no next try, and tell the owner to look at that session in agterm: the card of export-notes-in-order says "waits for the plan limit since 15:10, wake unread in session export-notes-in-order".
   1. At 15:10 the session of `export-notes-in-order` stops on the plan limit.
   2. At 15:25 Lem sends the wake message `lem: export-notes-in-order limit` as mail to the session, and the message stays in its mailbox.
   3. At 15:40 Lem sends nothing, since the message of 15:25 still waits.
   4. At 15:41 the card says "waits for the plan limit since 15:10, wake unread in session export-notes-in-order", where today it says "next try 15:55", a try that sends nothing either.
   - no test: the chip reaches no topic of `flow.topics` and changes no file's layout; the pictures of the card and the header and the review prove it. The pictures are media/wake-unread-card-before.png and media/wake-unread-card-after.png, and media/wake-unread-header-before.png and media/wake-unread-header-after.png: the board of the browser level's afternoon with no demo mark, served by the code of the base and of the branch, with the task coupon-has-a-slug in the record of the wait since 16:10, a `tried` act after it, and its line `lem: coupon-has-a-slug limit` still in the fake terminal's mailbox; the base says "next try 17:10", the branch "wake unread in session coupon-has-a-slug".
2. When the wake message leaves the session's mailbox, the card shows the next try again at the board's next refresh, or the chip goes away when the session no longer waits for the plan limit: once the message of 15:25 left the mailbox of the session export-notes-in-order and the wait holds, the card says "waits for the plan limit since 15:10, next try 15:55".
   - no test: the chip reaches no topic of `flow.topics` and changes no file's layout; the review proves it. The pictures are media/wake-left-card-after.png and media/wake-left-header-after.png: the same board on the branch with the line read from the mailbox, which says "next try 17:10" again; the picture before is media/wake-unread-card-before.png, since the base shows the next try whether the line waits or not.
3. Lem sends a session that waits for the plan limit one wake message and no second one while the first waits unread, and that session gets no row in "Waits for you" and no note in the Inbox on purpose, also when the message stays unread for hours: at 15:40 the session of export-notes-in-order gets nothing new, and "Waits for you" lists nothing for it.
   - no test: the change keeps behavior; the suite holds it.
4. The files of a task that this release writes can still be read by the release before, and the other way round: no file's layout changes, and lem session list only adds one new field and keeps every field it has under its old name.
   - no test: no file's layout changes; the review reads the diff for one.

## How it works

The chip of a task whose session waits for the plan limit, at each refresh of the board.

```mermaid
flowchart TD
  A["The session waits for the plan limit"] --> B{"Did Lem send the wake message of the newest try?"}
  B -->|"no"| C["The chip says since when, and the next try"]
  B -->|"yes"| D{"Does the message still wait in the session's mailbox?"}
  D -->|"no"| C
  D -->|"yes"| E["The chip says since when, wake unread in session NAME"]
```

## Tasks

1. **The session list reads whether the limit's wake line waits unread, and the chip says it.** Serves criteria 1, 2, 3 and 4. Tests after: no criterion gets a test (rule 2 of "The rules of a test" in `agents/lem-tester.md`), so the tester does not start.
   - `src/lem/app/sessions/listing.py` (`Listed`, `entry`, `waits_of`): a new key beside the others, with a default, that says whether the line `lem: SLUG limit` of the session's newest `tried` act still waits in the mailbox of the pane its open names. Read it only for a session that waits for the plan limit (the record of the wait lists it, or its newest turn is the limit) and has a `tried` act after the 429 it waits with. The read is `Terminal.waiting`, with `seen=` the pane the list already read, as `unheard.unheard_of` reads a wake's line; the side is `seen.side_of` of the session's open, as `limit_step.side_of` gives it. A read that fails (`Fault`, `Refusal`) counts as not unread. No age is needed: the line is unread while it waits.
   - `unheard.py` stays as it is: the limit's line is still no wake there, and the session is never `unanswered` for it, so no `deaf` row comes (criterion 3).
   - `src/lem/model/owner/looks.py` (`Session`): a key beside `waits` and `next_try`, with a default, for the unread line; `src/lem/app/owner/sessions.py` (`session_of`) fills it from the list's entry, with the session's name as the list gives it (`Listed.name`).
   - `src/lem/board/views/marks.py` (`limit`, `LIMIT`): with the line unread, the label is "waits for the plan limit since 15:10, wake unread in session NAME", with no next try. The hover adds one sentence: the wake message waits unread in that session's mailbox; look at that session in agterm. The card and the header show the hover (decision 5). The chip's look stays `lem` and its icon `clock`, as the docstring says: no row of "Waits for you" stands beside it.
   - `src/lem/model/owner/need.py` and `src/lem/app/sessions/limit_step.py` stay as they are (decisions 1 and 3).
   - Pictures: the card with the chip before and after, when a fixture of the browser level can show a card whose session waits for the plan limit (`tests/browser/`); else one line in the report of why none could be taken.
2. **The docs say the chip.** The writer. `docs/board.md`, "The plan limit": the chip says "wake unread in session NAME" in place of the next try while the wake message waits in the session's mailbox; look at that session in agterm then. It also says that the task gets no row in "Waits for you" for it, on purpose, also when the message stays unread for hours. Each other page of `docs/` that quotes the chip's words.

## Decisions

1. **"The task's row" is the task's card and its header, and "Waits for you" keeps no row.** The plan of 2026-12-11 (`docs/plans/2026-12-11-plan-limit-waits-and-wakes-in-place.md`, criterion 6, which the owner approved) calls the chip "the board's row of a task that waits for the limit", and says that "Waits for you" shows no row for it and the Inbox gets no note. The ask names no row of "Waits for you". Rests on: the owner's approved criterion of 2026-12-11. Undo: a `session` row in `need.session_rows` for an unread line.
2. **"The pane" is the session's name as agterm shows it in its sidebar** (`Listed.name`), since that is what the owner finds in agterm; a click on the card goes to the session already. Undo: name the side too.
3. **The server's try stays on record when its line was not sent.** Decision 10 of the plan of 2026-12-11 keeps it, so that the next try goes to the next oldest pane and one stuck pane does not hold the others; the ask keeps "one wake and no second one". The board, not the record, stops showing a next try for that task. Undo: no record of a try whose line was not sent, in `limit_step.sent`.
4. **Unread is the line in the mailbox, read by the board.** A line that left the mailbox with no turn after it (a parked Claude Code process, `unheard.taken`) is taken for this chip. Rests on: the ask's "until the session takes the wake". Undo: read the signs as `unheard.taken` does.
5. **"Tell the owner to look at that session in agterm" is the chip's hover, beside a label that names the session.** The other chips of a session do the same (`marks.py`, `SESSIONS`: "look at the session in agterm" in the hover of `unread`). A phone shows no hover, and the owner cannot act in agterm from a phone either; the label still names the session there. Rests on: the chips of today. Undo: put the words in the label, which a narrow card cuts.
6. **The criteria are the experts' picks.** The personas flagged all four; the dialectic settled criterion 4 (decision 9 of the record) and found breaks in the personas' rewrites of 1 to 3 ("restart" means a fresh session in Lem, Lem never sees the limit lift); experts of two families picked the lead's repair, option C, of each (decisions 10 to 12).

## What it will not verify

- The wake in a live pane with a mailbox that keeps the line: the review and the pictures show the chip from the board's inputs; the trial of 2026-12-12 (`.claude/reviews/2026-12-12/astra-deep-review/limit/evidence/wake.tsv`) showed such a pane on a copy.
