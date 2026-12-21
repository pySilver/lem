# The empty "Waits for you" column links to the waits, and a queued card names its true holder

careful: no. The change is the board's words and one link in the columns view; it writes no record and keeps the stored queue line in Activity, so no topic of `flow.topics` is in reach (checked against each one: no merge, push, record write, settings read, hook or plugin change).

## Acceptance criteria

Size: full, because two board displays change, each read by more than one view.

1. When the column "Waits for you" has no card and the workspace has a wait elsewhere, the empty column shows one link "See all waits" to the waits view of this workspace, and the badge and the column keep their own counts.
   1. Task gift-note is in Building, and its session is gone.
   2. The sidebar badge says "Waits for you 1", and the column "Waits for you" holds 0 cards.
   3. On a phone at 390 px, the tab says "Waits for you 0", and the empty column shows "See all waits".
   4. A tap on "See all waits" opens the waits view of that workspace, which lists gift-note's wait.
   5. The column lists no wait itself.
   - no test: the board's words and one link, no topic of `flow.topics`; the pictures `waits-link-building-no-session-{before,after}-{phone,desktop}.png` and `waits-link-building-no-session-opened-waits-after-{phone,desktop}.png` in the task's `media/` show it at 390 px and at a desktop width.
2. When nothing waits in the workspace, the empty column "Waits for you" shows "Nothing waits for you", with no link.
   - no test: the empty words stay as on the base, no topic of `flow.topics`; the pictures `waits-link-no-wait-{before,after}-{phone,desktop}.png` in the task's `media/` show them.
3. A queued task's card and its large card name only the tasks that still hold it, the same tasks as the "Waits for" of its panel's header.
   1. Task part-three is queued after part-one and part-two.
   2. Part-one landed, and part-two is still building.
   3. The header's "Waits for" says it starts after "Part two" ends.
   4. The card and the large card say the same, and name "Part one" nowhere.
   - no test: the board's words, no topic of `flow.topics`; the pictures `queued-card-part-three-{before,after}-{phone,desktop}.png` and `queued-panel-part-three-{before,after}-{phone,desktop}.png` in the task's `media/` show it at 390 px and at a desktop width.
4. A queued task whose dependency was dropped, and a queued task whose dependencies all landed and that waits for its turn, show in their card and large card what the "Waits for" of the header says for each.
   - no test: the board's words, no topic of `flow.topics`; the served HTML in the task's `reports/02-queued-card.md` shows the card and the large card of each case, and the lead's run of the board in Chromium printed each card's line (`drop-base was dropped: your word starts or ends this task` with the owner, `It starts when no checks or test runs wait on this Mac` alone and for the task whose dependencies landed); the pictures `queued-card-{after-dropped-owner,after-dropped-auto,turn-ready}-{before,after}-{phone,desktop}.png` and `queued-panel-{after-dropped-owner,after-dropped-auto,turn-ready}-{before,after}-{phone,desktop}.png` in the task's `media/` show it at 390 px and at a desktop width.
5. The task's Activity still shows the line written at the queue, as it was written, also after the dependency it names landed.
   - no test: the change keeps behavior there; it changes no file of `src/lem/board/views/activity/` or `src/lem/board/views/timeline/`, and the served HTML in the task's `reports/02-queued-card.md` shows the stored line in Activity after the change.

## How it works

The card and the large card take the queued task's wait from the one place the header reads it.

```mermaid
flowchart TD
  A["A queued task is shown"] --> B{"Does a task still hold it?"}
  B -->|"yes"| C["Card, large card and header: it starts after the tasks that still hold it"]
  B -->|"no, a dependency was dropped"| D["All three say what the header says for a dropped dependency"]
  B -->|"no, all landed"| E["All three say it waits for its turn"]
```

## Tasks

1. **The empty column links to the waits.** In the columns view, when Waits for you has no card and `waits` (the sidebar's count, `emptied` in `src/lem/board/views/tasks.py`) is above zero, the empty column shows the text `ELSEWHERE` and one link "See all waits" to the workspace's waits view (`{world.viewer.base}/waits`, the route of `VIEWS` in `src/lem/board/pages/routes.py`), drawn with the same partial the board uses for a link (`p.href`, as `older` does in `src/lem/board/templates/tasks.html`). With no wait, the column keeps "Nothing waits for you" and no link. The counts of `ktab` and `col-head` stay as they are. Remove `docs/backlog/the-phone-tab-waits-for-you-says-0-beside-the-badge-that-counts-1.md` once the look holds. Serves criteria 1 and 2. Files: `src/lem/board/views/tasks.py`, `src/lem/board/inputs/tasks.py` (a link on `Column` when needed), `src/lem/board/templates/tasks.html`, the board's CSS only when the link needs a style. Tests after: no criterion takes a test; the builder runs the unit and browser case files of the board's columns screen (`tests/browser/test_board_screens.py`) and edits a case only where the change breaks its assertion.
2. **A queued card names its true holder.** Find where the card's line (`line_of` in `src/lem/board/views/cards.py`) and the panel's large card take a queued task's stored state line (`words.said`, whose `patterned` turns `after: SLUG` into "it starts after “TITLE” ends", and `telling.said`); for a `queued` task with `after`, both say what `waits_for` of `src/lem/board/views/panel/waiting.py` says (`starts_after` by `behind.holding`, `RUNS_WAIT` or the queue's failure once `after_ready`, and the words of a dropped dependency of `dropped_before` in `src/lem/board/views/panel/answer.py`), from that one function and not from a copy. Activity and the timeline keep the stored line as written. Remove `docs/backlog/a-queued-task-s-card-and-large-card-quote-a-stored-line-that-names-a-dependency.md` once the look holds. Serves criteria 3, 4 and 5. Files: `src/lem/board/views/cards.py`, the large card's view in `src/lem/board/views/panel/` or `src/lem/board/views/timeline/`, `src/lem/board/views/panel/waiting.py` when a part of it must be shared. Tests after: no criterion takes a test; the builder runs the unit and browser case files of the screens it touches (`tests/browser/test_board_screens.py`, `tests/browser/test_panel_screens.py`) and edits a case only where the change breaks its assertion.

Each builder checks its display on the built board, served from the worktree with disposable records in a throwaway home (never the owner's), at 390 px and at a desktop width, and saves the pictures in the task directory's `media/`.

## Decisions

- The link goes to the waits view and copies no row of it: the ask says "Do not copy the list".
- The card and the large card take the header's words for a queued task, so the three cannot part again: the ask says "as in the header".
- Criteria 1, 3, 4 and 5 stay as written, unsettled by the ladder (decisions 3 to 6): the personas flagged their words, the dialectic confirmed a break in each rewrite, and the experts split. So the pull request is not green for it.
- For criteria 3 and 4 the card and the large card take the text of `waits_for` itself, whatever its branch: the owner's row for a dropped dependency of a task that runs with him, `starts_after` while a dependency still runs, `RUNS_WAIT` or the queue's failure once `after_ready`, and no queue words once its turn was given or it has a hold. An autonomous task's dropped dependency reaches `after_ready` and so the turn line (`after_rows` in `src/lem/model/owner/held.py`, `session_refusal` in `src/lem/model/task/behind.py`).
- No documentation task: no page of `docs/`, `README.md` or the stage files names these texts (searched for "No task needs your step", "See all waits" and "starts after").

## What it will not verify

- The tablet width of the columns view: the change is inside one column, and the phone and desktop widths show it.
