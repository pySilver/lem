# A "busy" that could not take one task's question says so, keeps its row and tries again

careful: yes, because task 2 makes the board's server take a question's recommended option for the owner at a later look ("A decision that is the owner's is taken without him"): a try after his "back" would take his decision without him.

Finding 1 of the review pair Opus 5.5 and Sol 6.2 of 2026-12-06
(`.claude/reviews/2026-12-06/pairs/pair2-opus.md`; Sol's answer "sharper" in
`pair2-sol-answers-opus.md`). The request came from the maintaining session, not from the owner.

## Acceptance criteria

Size: full, because the fix has three rules in three places: the command's line, the board's row and the server's look.

1. After the owner's "busy", Lem's line names each task whose question Lem could not take, with the reason. A "busy" that took every question says the line of today.
   1. export-notes-in-order is in its interview, and its question "Keep an empty cell for a missing note?" waits in the owner's Inbox.
   2. The Inbox does not run.
   3. At 08:00 the owner types `/lem busy`.
   4. Lem's line says that he is busy since 08:00, names export-notes-in-order with the reason (the Inbox does not run), and says that Lem tries that task again when the Inbox answers.
2. A task whose question Lem could not take at a "busy" keeps its row in "Waits for you" while the question waits. The row leaves when a sweep takes the question.
   1. The same task, after the "busy" of criterion 1.
   2. "Waits for you" still shows export-notes-in-order with its question.
3. While the owner is busy, the board's server tries each such task again at each look of the Inbox, and the first try that the Inbox answers sends the task alone.
   1. The same task, after the "busy" of criterion 1.
   2. At 08:05 the Inbox runs again.
   3. At the server's next look, the question leaves the owner's Inbox with "No longer asked: you are busy", and Lem takes its recommended option.
   4. The row of export-notes-in-order leaves "Waits for you".
4. After the owner's "back", the server tries no task again: a question that Lem could not take stays his.
   1. The same task, after the "busy" of criterion 1.
   2. At 08:03 the owner types `/lem back`.
   3. At 08:05 the Inbox runs again, and the server looks.
   4. The question stays in his Inbox, Lem takes no option for it, and its row stays in "Waits for you".

## How it works

```mermaid
flowchart TD
  A["The owner says busy"] --> B{"Lem takes the task's question?"}
  B -->|"yes"| C["The task goes alone, and its row leaves"]
  B -->|"no, the Inbox refused a call"| D["The line names the task and the reason, and its row stays"]
  D --> E{"The owner still busy at the next look?"}
  E -->|"no, he said back"| F["The question stays his"]
  E -->|"yes"| G{"The Inbox answers?"}
  G -->|"no"| D
  G -->|"yes"| C
```

## Tasks

1. **The line and the row** (criteria 1 and 2). `line_of` in `src/lem/app/owner/busy.py` names
   each task of `Swept.left` in every repository, with its reason, after the line of today, and
   says that Lem tries it again when the Inbox answers; a repository that is no workspace (a
   `left` with no `SLUG: ` prefix) is named as a repository. With nothing left, the line stays
   word for word. `goes_on` in `src/lem/model/owner/turns.py` keeps a wait of the shape his under
   "busy" while the task's record holds a question that the sweep takes
   (`model/owner/owed.py`, `asked`), so `held.hold_rows` gives the row again. A task that went
   alone by its own "go alone" is not changed. Tests: a unit case of `line_of` with one `left`
   task and with none; a unit case of `his_turn` under "busy" with an open question and with
   none; one case where the sweep's Inbox call is refused for one task (the fake Inbox of
   `tests/fakes/plannotator.py`), which shows the line and the row. Files:
   `src/lem/app/owner/busy.py`, `src/lem/model/owner/turns.py`, tests under `tests/unit/owner/`.
2. **The try again at the server's look** (criteria 3 and 4). A fourth step of the Inbox look,
   after the owner's words (`src/lem/addons/inbox/before.py`), in a module of its own: when
   `busy.json` of Lem's home folder says busy, it runs `busy_repos.owed` for the workspace with
   that word, bound as the server binds the take of a joined machine's word
   (`alone_reach.served`). It runs only while the Inbox runs (`door.status().running`, as
   `words.step`), so a look with the Inbox down reads nothing. After "back", `owed` sweeps nothing
   (`owed.owes` reads the word in force), and the sweep's write reads `busy.json` again
   (`busy_task.still`). Its fault is a line of the look's problem, as the other steps' are. The
   docstrings that say only a joined machine sweeps again (`app/owner/busy.py`,
   `app/owner/busy_task.py`, `app/owner/busy_repos.py`, `model/owner/owed.py`,
   `addons/peers/busy_take.py`) say the server's look too. Tests: the case of task 1, then a look
   with the Inbox up, which withdraws the question, takes its option and drops the row; the same
   with "back" before the look, which leaves the question and the row. Files:
   `src/lem/addons/inbox/before.py`, a new module under `src/lem/addons/inbox/`, the docstrings
   named, tests under `tests/unit/addons/`.
3. **The documents** the change makes false. `docs/when-lem-needs-you.md`, the bullet of "busy":
   a task whose question Lem could not take is named in the line, keeps its row, and goes alone
   at the server's next look after the Inbox answers. `skills/lem/stages/correct.md`: check that
   its text on the line of "busy" stays true with the longer line; change it only if it is false.

## Decisions

- **The retry runs in the server's Inbox look, not in a board duty.** The look runs only while
  the Inbox runs, which is the one case where a try can succeed; a duty every 20 s would read the
  records with the Inbox down too. It rests on `addons/inbox/words.py`, `step`, which returns
  early when `door.status()` is not running.
- **This changes a choice of 2026-12-05.** `docs/plans/2026-12-05-go-alone-review-fixes.md` left
  the retry on the first machine to a second typed `lem owner busy`. That was a choice of the
  maintaining session, not a ruling (no bullet of `docs/rulings/rulings.md` names it); this
  request asks for the server's retry.
- **The row comes from the record, not from the sweep's result.** The board reads whether a
  question that the sweep takes is still open in the task's record, so it needs no new record of
  what the sweep left, and a later sweep by any path (a typed "busy", a joined machine, the
  server) takes the row away. It rests on `model/owner/owed.py`, `asked`.
- **No change of a record's form.** Nothing new is written: the two-release rule is not reached.

## What it will not verify

- A real Plannotator that stops: the tests use the fake Inbox of `tests/fakes/plannotator.py`.
- A "busy" replied in the owner's Inbox while it fails for another task: the retry of task 2
  covers it, but its line goes to the server's log as today, and no case reads that log.
