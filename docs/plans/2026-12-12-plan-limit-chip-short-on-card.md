# The plan-limit chip is short on the card, and a second window shows its unread wake

careful: no, because the change is the words of one chip on a task's card, a style rule of the task panel's header, and the window in which the board reads a pane's mailbox; no topic of `flow.topics` is in reach: no pull request, merge, record, decision, setting, hook or developer's file changes, and `lem session list` keeps every field it has.

## Acceptance criteria

Size: full, because the card, the task panel's header, the read of the session list and a page of the docs change.

1. On a card, the chip of a session stopped on the plan limit shows only the next step: "wake unread" while Lem's wake message sits unread in the session's mailbox, otherwise "next try HH:MM" once the next try is set, otherwise "waits for the plan limit"; the full line, with the start time and the session's name, stays in the chip's hover and in the panel's header.
   1. At 15:10 the session of `export-notes-in-order` stops on the plan limit.
   2. Before Lem's first look at the wait, the card says "waits for the plan limit".
   3. Lem sets the next try to 15:25, and the card says "next try 15:25".
   4. At 15:25 Lem sends the wake message, and it stays in the session's mailbox.
   5. The card says "wake unread", where today it says "waits for the plan limit since 15:10, wake unread in session export-notes-in-order" and runs past a card 390 pixels wide.
   - no test: the chip reaches no topic of `flow.topics` and changes no file's layout; the pictures media/card-wake-unread-before-390.png, media/card-wake-unread-after-390.png, media/card-next-try-before-390.png and media/card-next-try-after-390.png of the task directory and the review prove it.
2. The task panel's header still shows the full wait sentence with the session's name, and at phone widths 375, 390 and 430 that sentence wraps onto more lines inside the header without cutting a word or running past the edge; at 390, the header of export-notes-in-order shows "waits for the plan limit since 15:10, wake unread in session export-notes-in-order" on two lines.
   - no test: a style rule of the header reaches no topic of `flow.topics`; the pictures media/head-wake-unread-before-375.png to media/head-wake-unread-after-430.png of the task directory (cut by an ellipsis on the base, two lines on the branch at 375, 390 and 430) and the review prove it.
3. A session waiting for the plan limit shows "wake unread" on its card, and the full wait sentence in its header, whichever agterm window it runs in: when export-notes-in-order waits in a window other than the board's with its wake message unread, its card says "wake unread" (today it wrongly says "next try 15:55") and its header says "waits for the plan limit since 15:10, wake unread in session export-notes-in-order".
   - no test: the read of a mailbox reaches no topic of `flow.topics` and changes no file's layout; the hand check with the unit level's fake terminal in reports/02-read-in-any-window.md of the task directory (another window with the line unread: False on the base, True on the branch) and the review prove it.

## How it works

The chip of a task whose session waits for the plan limit, at each refresh of the board.

```mermaid
flowchart TD
  A["The session waits for the plan limit, in any window"] --> B{"Does Lem's wake message wait in its mailbox?"}
  B -->|"yes"| C["Card: wake unread"]
  B -->|"no"| D{"Is the next try known?"}
  D -->|"yes"| E["Card: next try 15:55"]
  D -->|"no"| F["Card: waits for the plan limit"]
  C --> G["Header and hover: the whole line, with the session's name"]
  E --> G
  F --> G
```

## Tasks

1. **The card's chip says only what comes next, and the header's chip wraps.** Serves criteria 1 and 2. Tests after: no criterion gets a test (rule 2 of "The rules of a test" in `agents/lem-tester.md`: the chip reaches no topic of `flow.topics` and no file's layout changes), so the tester does not start.
   - `src/lem/board/views/marks.py` (`limit`): the card's label is "wake unread" while `Session.wake_unread_in` is set, else "next try HH:MM" when `next_try` is set, else "waits for the plan limit". The header's label stays the whole line it is today. The hover (`title`) of both is the whole line, then the words of the wait as today (`LIMIT`, `unread_hover`). The look stays `lem` and the icon `clock`.
   - `src/lem/board/views/chips.py` (`chips`) takes the card's chip; `src/lem/board/views/panel/tags.py` (`tags`) takes the header's.
   - `skills/lem/assets/board.css`: a chip in `.p-tags` wraps as a chip in `.tc-chips` does today (`height: auto`, `white-space: normal`, `overflow-wrap: anywhere`, and its `span` with `overflow: visible`), so that no header chip is cut with an ellipsis. Check whether a built asset carries `board.css` (`built` in `.lem/settings.toml`) and build it when it does.
   - Pictures, in the task directory's `media/`: the card before and after at 390, and the header after at 375, 390 and 430 with the panel open and the line wrapped. Take them from the board of the browser level's fixture (`tests/browser/`), served by the code of the base and of the branch, with a task in the record of the wait, a `tried` act after its 429 and its line `lem: SLUG limit` still in the fake terminal's mailbox, as the plan of `docs/plans/2026-12-12-unread-wake-shows-on-the-board.md` took its pictures. A Chromium started by hand takes `--use-mock-keychain` and a throwaway `--user-data-dir`.
2. **The read of an unread wake finds the session in any window.** Serves criterion 3. Tests after: no criterion gets a test, for the reason of task 1.
   - `src/lem/app/sessions/limit_unread.py` (`unread`): when the list's read of the terminal (`shown.pane`) does not hold the session, read the mailbox all the same with `Terminal.waiting(..., seen=None)`, which finds the session in any window of this Mac (`AgtermLooks.waiting`, `surface_of`, `anywhere`). A session in no window stays not unread: that read's `Unanswered` is a `Fault`, which `unread` already catches. The read runs only for a session that waits and has a `tried` act after its 429, as today.
   - Its docstring, and the docstring of `listing.py` where it says which pane is read, say the new rule.
   - Check it with the fake terminal of the unit level: a session that the command's window does not list, whose line waits in the mailbox, reads as unread.
3. **The docs say the short chip.** The writer. `docs/board.md`, "The plan limit": line 55 says that the card and the header show "waits for the plan limit since 15:10, next try 15:25", and lines 69 to 74 that they show "waits for the plan limit since 15:10, wake unread in session gift-note"; both become false. The card shows "next try 15:25" or "wake unread"; the header and the card's hover show the whole line with the session's name. Each other page of `docs/` that quotes the chip's words.

## Decisions

1. **The card's label with no next try and no unread wake is "waits for the plan limit".** A session the list reads as waiting before the board's server set its next try (`listing.waits_of`) has neither; a chip with a clock and no words says nothing. Rests on: the header's line starts with the same words. Undo: another label in `marks.limit`.
2. **The card's hover keeps the whole line.** The ask moves the whole line to the header; the hover costs no room on the card and still shows the session's name at the Mac. Undo: the short label in the hover too.
3. **A session in another window is read where it is, and the landed rule "a session with no listed pane is never unread" goes.** That rule was a decision of the task unread-wake-shows-on-the-board, and review 2 of its pull request (pySilver/lem#356) found it as a must-fix. The terminal already finds a session in any window for a read of its mailbox and for a wake (`AgtermLooks.tell`). Its cost is one list of windows and one read of each window's tree, only for a session that waits, was tried, and is not in the command's window. Undo: return to `pane is None: return False`.
4. **The header's chips all wrap, by one style rule.** Only the plan limit's chip is long today, and a wrapped short chip looks the same as before. Undo: a rule for the clock chip only.

## What it will not verify

- A real second agterm window with a live pane: the unit check uses the fake terminal; `AgtermLooks.waiting` with no `seen` already reads in any window (`window=False`), and the review reads that path.
