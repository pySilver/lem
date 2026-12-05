# The merge and the messages in the Inbox, and no Web Push

careful: yes, because the merge question is the owner's merge ("The landing lets through a change that should not land: ... one a person should merge" and "A decision that is the owner's is taken without him": a message that a bad part refuses keeps his merge question from him), the digest reads the tasks' records after the prune ("A task's record is lost or wrong"), the notes come back into the reviewer's backlog items, and the step rewrites `docs/rulings/history.md` ("A change bends a ruling of the owner").

Step 5 of `docs/plans/2026-12-03-lem-on-plannotator.md` (its parts 5 and 6, and part 7, step 5),
as the owner changed it on 2026-12-05. The task's outcome, its Today and After, is in the task's
`task.md`; the owner's directions are in its `directions.md`; his five answers of the interview are
in its `interview-notes.md`. This plan follows all three.

## Acceptance criteria

Size: full, because the merge's Inbox message, a new weekly digest, the Inbox messages of the night and the retro, a new setting and the removal of Web Push reach the board server, the Inbox add-on, the landing and the docs.

1. The Inbox message of a merge that is the owner's holds the merge agent's review and every picture of the task's `media/` folder, each Before and After pair side by side first, then the other pictures.
   1. The merge agent calls the owner on `board-row-shows-age`.
   2. Its `media/` folder holds `row-before.png`, `row-after.png` and `legend.png`.
   3. His Inbox message shows the question "Merge board-row-shows-age at commit TIP?", the review, `row-before.png` beside `row-after.png`, then `legend.png`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_pictures.py` in `tests/unit/addons/outside/test_inbox_pictures.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_media.py` in `tests/unit/task/test_media.py`
2. The message of every merge that is the owner's also attaches the explainer page, made by the pull request path of `plannotator-visual-explainer`: a short summary, the reason, a tour of the files, a map of the risk and where to look. That holds for each reason of the call: a careful change, a change that is not green, `branch.land = "owner"`, his "I review this one", and the merge agent's call on a green change for his eye. A setting, on by default, turns the page off.
   1. The task `board-row-shows-age` is green and not careful, and the merge agent calls the owner for the row's colors, a look that is his.
   2. His Inbox message attaches `explainer.html` beside the review.
   3. With the setting off, the same message comes with no explainer page.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_explainer.py` in `tests/unit/addons/outside/test_inbox_explainer.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_own_explainer.py` in `tests/unit/settings/test_own_explainer.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_explainer_page.py` in `tests/unit/landing/test_explainer_page.py`
3. A merge that the merge agent makes alone sends no Inbox message and makes no explainer page: the task `long-card-values-sit-well`, green and merged by the agent at 14:10, shows in the next digest and on the board's view of what merged, and nowhere in the Inbox before that.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_digest.py` in `tests/unit/addons/outside/test_inbox_digest.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_pictures.py` in `tests/unit/addons/outside/test_inbox_pictures.py`
4. A part of the merge's message that Lem cannot attach never keeps the question from the owner: the message goes with the parts that are there and one line for each part that is not, with why. When the `plannotator-visual-explainer` skill is not where Claude Code reads it, the message of `board-row-shows-age` goes with its review and pictures and the line "Missing: the explainer page, because the skill plannotator-visual-explainer is not installed for Claude Code; run lem doctor".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_pictures.py` in `tests/unit/addons/outside/test_inbox_pictures.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_explainer.py` in `tests/unit/addons/outside/test_inbox_explainer.py`
5. Each machine's board server sends one Inbox digest a week, on Monday at 08:00 local time, of the tasks that merged on that machine in the 7 days before: each task with its title, what merged and why from its merge review, and its pull request. The subject names the machine. A week with no merge sends nothing, and a restart of the server sends no second digest for the same week.
   1. In the week before Monday 2026-12-08, 48 tasks merged on the MacBook and 3 on the Mac mini.
   2. At 08:00 the MacBook's Inbox gets one digest of 48 tasks, with the MacBook in its subject.
   3. The Mac mini's server sends its own digest of 3 tasks, and no task is in both.
   4. The MacBook's server restarts at 08:05, and no second digest comes.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_digest.py` in `tests/unit/addons/outside/test_inbox_digest.py`
6. The digest lists each task that merged in its week, also when the task's files were removed before Monday: with `state.keep_days = 1`, the task `long-card-values-sit-well`, merged on Tuesday, still shows in Monday's digest with what merged and why.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_digest.py` in `tests/unit/addons/outside/test_inbox_digest.py`
7. The night's proposals and the retro each reach the owner's Inbox as one message, after the reviewer's read, with a file attached that he can read and mark: each proposal with the reviewer's verdict, and the Backlog item it became. The night of 2026-12-06 with three proposals sends one message, whose file shows proposal 1 refuted and proposals 2 and 3 filed as items.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_proposals_told.py` in `tests/unit/addons/flow/test_proposals_told.py`
8. The owner's note on a proposal's line of that file comes back to Lem after the night's or the retro's session has closed: the board's Backlog shows the note on that proposal's item, and the next retro reads it. The note starts no task and drops no item.
   1. His Inbox gets the night's message of 2026-12-06, and the night's session has closed.
   2. He puts the note "too big, split it" on the line of proposal 2.
   3. The Backlog item of proposal 2 shows "too big, split it" on the board.
   4. The next retro reads the note. The item stays undecided until he starts it or drops it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_proposals_notes.py` in `tests/unit/addons/flow/test_proposals_notes.py`, `tests/unit/addons/flow/told.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_backlog_notes.py` in `tests/unit/board/views/test_backlog_notes.py`, `tests/unit/addons/flow/told.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/outside/test_inbox_notes.py` in `tests/unit/addons/outside/test_inbox_notes.py`, `tests/unit/addons/flow/told.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_file_notes.py` in `tests/unit/asks/test_file_notes.py`
9. Lem sends no Web Push: no change of what waits sends a push to a device, the board has no notifications control, `lem serve` has no push test, and the app no longer depends on `pywebpush`. His phone gets its ping from the Plannotator Inbox alone.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_no_web_push.py` in `tests/unit/board/service/test_no_web_push.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_board.py` in `tests/unit/settings/doctor/test_board.py`
10. The board stays whole after Web Push goes: every view, the view of what merged and the night's too, each task's pictures, the way in from the phone through the door, and "Add to Home Screen" work as today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_no_web_push.py` in `tests/unit/board/service/test_no_web_push.py`
11. The docs say how Lem works now: `docs/phone.md` and `docs/rulings/history.md` no longer say that the board pushes, the docs name `plannotator review PR_URL` for the owner's read of a pull request's diff, and the candidates "Review" and "Digest" are gone from `docs/backlog/add-ons-after-the-core.md`, whose other candidates stay.
   - no test: sentences of the pages `docs/phone.md`, `docs/when-lem-needs-you.md` and `docs/rulings/history.md` and of the backlog file, which the guides' cases build and read

## How it works

The merge question, from the merge agent's read to the owner's Inbox. The board server sends it,
as today; what is new is the pictures in its text, the explainer page that the task's session has
made, and a short hold while that page is made.

```mermaid
flowchart TD
  A["The merge agent's read is on record"] --> B{"Is the merge the owner's?"}
  B -->|"no"| C["The agent merges: no message, the Monday digest lists it"]
  B -->|"yes"| D{"Is the explainer setting on?"}
  D -->|"no"| M["The message goes now, with no page and no Missing line"]
  D -->|"yes"| E{"Is the skill where Claude Code reads it?"}
  E -->|"no"| N["The message goes now, with the Missing line that says run lem doctor"]
  E -->|"yes"| F["The task's session starts a builder that makes explainer.html"]
  F --> G{"Page made, or given up, before the time limit?"}
  G -->|"made"| H["The message goes with the review, the pictures and the page"]
  G -->|"given up, or the limit passed"| I["The message goes with a Missing line that says why"]
```

The digest, once a week on each machine:

```mermaid
flowchart TD
  A["The server's look at the Inbox, every 10 seconds"] --> B{"Is it Monday 08:00 local time or later, this week?"}
  B -->|"no"| Z["Nothing"]
  B -->|"yes"| C{"Did this repository's digest of this week go?"}
  C -->|"yes"| Z
  C -->|"no"| D{"Did Lem record a merge here since the last digest?"}
  D -->|"no"| E["No message; the week is marked done"]
  D -->|"yes"| F["One message: each task with its title, why and pull request"]
  F --> G["The week is marked done"]
```

The notes on the night's and the retro's file:

```mermaid
sequenceDiagram
  participant R as The retro's session
  participant I as The Inbox
  participant S as The board server
  participant B as The Backlog item
  R->>I: one message per day, the file of proposals and verdicts attached
  R->>R: closes
  I->>S: the owner's reply with his note on proposal 2
  S->>B: the note, under the item's notes
  Note over B: The board shows it, the next retro reads it
```

## How it holds the load

- **48 merges in one digest.** One line per task (title, the merge read's one-line why, the pull
  request's number and link) is about 200 characters (unmeasured estimate), so 48 lines are about
  10 KB, under the 16 KB that `read_thread` shows whole (`plannotator inbox --help`, 0.29.18). The
  digest reads only the tasks' `task.json` files, which the prune keeps (task 4), so it reads 48
  small files once a week.
- **64 pictures in one message.** The pictures go in the message's text as `![alt](/abs/path)`,
  which the Inbox shows and never refuses: a picture it cannot show is named in
  `images_not_shown`, and the message still goes (the same help). No picture is an attachment, so
  no picture can refuse the send. Each pair is three lines inside the question block; the other
  pictures follow, one to a line. 64 pictures are under 200 lines of text, a few KB.

## Tasks

1. **Web Push leaves the board** (criteria 9, 10). Remove `src/lem/board/push/` but for its two
   parts that are no push: the server's own address table (`routes.py` without the six push
   routes, moved to `src/lem/board/own_routes.py`, its order kept, `*aliases.ROUTES` last) and
   the home-screen manifest (`manifest.py`, moved to `src/lem/board/manifest.py`). Remove
   `src/lem/adapters/notify_push*.py`, `src/lem/cli/serve/push_test.py` and its line in
   `cli/serve/verbs.py`, the watcher in `board/serving.py` and `board/app.py`, the `push` key of
   `GET /api/server` (`board/own.py`, `Told`), the doctor's notifications row
   (`cli/doctor/door_rows.py`, `machine_parts.py`), `templates/push.html` and its two
   includes, `push.css` and its link, `sw.js`, `tools/board-kit/controllers/push.js` and its two
   lines in `controllers/index.js` (then build `vendor/board-app.js` again with the `[built]`
   command of `.lem/settings.toml`), the worker's block of `eslint.config.mjs`, `"/api/push/"` of
   `tools/board_timing.py`, and `pywebpush` of `pyproject.toml` (then `uv lock`). The tests: remove
   `tests/unit/board/service/test_push.py`, and the push parts of `test_review.py`,
   `test_routes.py`, `test_a_view.py`, `test_scale.py`, `tests/unit/settings/doctor/test_board.py`,
   the `pywebpush` entries of `test_command.py` and `tests/unit/cli/test_tree.py`, the `push-test`
   entry of `tests/unit/cli/tree.json`, the push case of `tests/journeys/test_server.py` and the
   push parts of `tests/journeys/test_hard_paths.py` (its board part stays), the eight
   `push-page` marks of `tests/browser/today/marks.json` and `.push` in `test_once.py`. Keep
   `RESERVED` of `board/workspaces.py` and `addons/peers/tailnet.py` as it is, the icon `bell`,
   the Turbo Stream "pushes" (`tests/unit/board/acts/test_pushes.py`,
   `tests/browser/test_pushes.py`) and `kernel/folders.py`'s `push.json` of a Lem 0.3 home. A new
   unit case asks the app for `/manifest.webmanifest`, a task's `media/` picture and `raw/` page,
   `/api/server` (no `push` key) and `/sw.js` (no worker), and one asks `lem serve push-test` for
   its Click error.
2. **The pair rule moves down, and the merge message shows the pictures** (criteria 1, 3, 4).
   The rule of a Before and After pair moves from `board/views/panel/shots.py` (`PAIR`) to a pure
   module of `model` that the board, `app/landing/merge_artifacts.py` and the Inbox add-on all
   read. It holds two lists of suffixes: the board's, as today (`merge_artifacts.PICTURES`, the
   pattern of `PAIR`), which the board's views keep, and the Inbox's eight picture kinds (PNG,
   JPEG, GIF, WebP, SVG, AVIF, BMP, ICO, `plannotator inbox --help`, "Images in body"), which the
   merge message takes, so a `legend.svg` of `media/` is in the message. The merge message
   (`addons/inbox/prepare.py`, `payload.py`, `body.py`, `merges.py`) puts each picture of the
   task's `media/` in its text, by its absolute path, but for one that the Inbox will not show
   by a fact Lem reads before the send: a file over the Inbox's 10 MB, or one that is not a
   regular file, or one over the Inbox's 50 megapixels; that one gets a `Missing:` line with why
   ("Missing: media/row-after.png, because it is 14 MB and the Inbox shows a picture of 10 MB at
   most"), in its pair's place. Lem reads each raster picture's width and height from its header
   with Pillow (`Image.open`, which reads the header and decodes no pixel), a new dependency of
   the app (`pyproject.toml`, then `uv lock`), by the rule that Lem takes the well-known library
   for a job; an SVG has no pixel size
   and is not checked. The Inbox's own list of pictures it will not show goes to the caller, not
   into his message (Plannotator 0.29.18, `imagesNotShownText`), so Lem's line is the one he
   reads. First each pair inside the question block in the Inbox's own form for it
   (`plannotator inbox --help before-after`, "Pictures and clips, with words": a `Where: media/NAME`
   line, then `Before: ![...](PATH)` and `After: ![...](PATH)`, which the card draws side by side
   and stacks on a phone), then the other pictures under the block, sorted; the review stays an
   attachment, as today, so that its Markdown cannot change the question block. Each attachment is checked as the Inbox checks it (a regular file inside the
   task's folder, no folder, no `.env` name); one that fails gets a `Missing:` line with why, and
   is not in `attachments`. A pending send is retried with its first payload and key, as today
   (`rules.pending`): the Inbox may have taken a send whose reply was lost (`Inbox.request` says
   "did not answer" for both), and only the same body under the same key comes back as that
   message instead of a second question. No file of a pending payload goes while its wait stays
   the same: a new read writes a new review and changes `review_digest`, a new tip changes `tip`
   (so `rules.pending` forgets the entry and prepares a new one), and the prune removes files of
   an ended task only. The Inbox may still refuse an attachment it cannot read, or one that
   changed while it read it (Plannotator 0.29.18, `recordInboxAttachments`, a `validation_error`
   whose `field` is `attachments[N]` and whose words name the path). On that refusal, an answer
   of the Inbox and no lost reply, Lem prepares the message again without that attachment, with
   its Missing line and the Inbox's reason, under a new key, so the question reaches him
   (criterion 4); a lost reply ("the owner's Inbox did not answer") keeps the retry of the first
   payload and key. The
   attachment of a pick by time (`merges.documents`' `event-N.md`, `merge_said`'s pick lines)
   goes, as `outside.md` says: no task of the release before has a pick. A merge with no live
   session also gets the pictures and the review, since the board server sends it either way and
   the merge is his on the board or GitHub: `prepare` loads the merge's files and pictures for
   every merge wait, not only one with `wait.session`, and `payload.words_of` puts them above
   the note (`note.merge_note`) when no session answers, as it puts them above the question when
   one does. A task whose session the guard logged as stopped keeps today's rule
   (`source.eligible_rows`): its one note stands for its other rows, the merge's too, and says
   what he can do; this task does not change which row reaches him.
3. **The explainer page** (criteria 2, 4). A setting `branch.explainer`, on by default, taken
   only in the developer's own files (`.lem/settings.local.toml` and the home file) and only as
   `false` (as `land` takes only `"owner"` there, `personal.OwnBranch`). The project's file does
   not take it: that file is committed, and a checkout on another machine with the release before
   would refuse a key it does not know (`settings/files.keyed`). The developer's own files are
   read by the one app of their machine (`harness/claude-code.md`, "lem"), so only the release
   that knows the key reads them once he writes it. The finder of the skill (`cli/doctor/explainer.py`'s folders and plugins)
   moves to `adapters/` so that the doctor, `lem land` and the server read one rule. The page is
   no step of the landing: `phases.due` and `lem land next SLUG` do not change, and name the
   owner's merge as today, so his merge from the board or a session (`merge_step.allowed`,
   `merge_word.admits`) is taken while the page is made, and a page that is not made yet holds
   nothing of his. For a merge that is the owner's, with the setting on and the skill found, the
   task's session runs `lem land explainer SLUG` once the read that calls him is on record (step
   7 of `land.md`, the bullet of a wait that is his); it prints the brief for the tip of that
   read, or says that no page is owed and why (the setting off, the skill not found, a read that
   does not call him). The brief names `prompts/landing.md` and its job "the explainer page", a
   new section of that file, as the landing's other jobs are (the builder's standing rules,
   `agents/lem-builder.md`, list the landing's jobs by name, and that line gets this one): load
   the skill, take its pull request path, write the page to the task's
   `explainer/TIP/explainer.html`, run no `plannotator annotate`, commit nothing and change no
   other file. The section allows that one write outside the worktree, as the job of the
   proposals' reviewer has writes of its own beside rule 1. The session starts one builder with
   it (`spawn-builder`) and records
   its end with `lem land explainer SLUG --tip TIP --made` or `--tip TIP --missing WHY`, which
   writes `explainer/TIP/explainer.json` (made, or the reason). Each file names its tip, so a
   builder of tip A that ends after tip B was proposed writes under A, and no message of B reads
   it; the command refuses a TIP that is not the tip of the newest read that calls him. The
   `Wait` gets no new key: the server holds the merge question by making no `Wait` for the
   merge row while the page of the read's tip is owed and neither made nor given up, for 20
   minutes at most from the read's `at` (unmeasured estimate of a builder's run with the skill).
   When the `Wait` comes, its payload is made once from the files as they are then: the page, or
   the Missing line that says why ("Missing: the explainer page, because it was not made in 20
   minutes" after the limit). A page made after the send changes no `Wait`, so the question that
   went is never withdrawn for it and a pick he saved on it stays; the page stays in the task's
   folder. The setting off: no hold, no page, no line. The skill not found: no hold, and the criterion's
   Missing line. No live session: no hold, and "Missing: the explainer page, because no session
   of the task runs to make it". `skills/lem/stages/land.md`, step 7, says when the session takes
   the step.
4. **The weekly digest** (criteria 3, 5, 6). The Inbox add-on's look, before its early return
   when nothing waits, asks for each repository whether its digest is due: Monday 08:00 local
   time has passed this week, and `state/digest.json` of that repository does not name this
   week. It waits for no look at GitHub: `board/duties/forge.tick` makes none while no pull
   request is watched, and writes its look's moment before it records the merges. `Merged.at` is
   the moment Lem recorded the merge (`reconcile.made` writes `world.now`), so a pull request
   merged on GitHub at 07:55 that Lem records at 08:01 is in the next Monday's digest, once. A
   server that did not run at 08:00 sends at its first Inbox look after it, up to the next
   Monday. The digest's window runs
   from the moment the last digest of the repository went (`digest.json` keeps it) to the moment
   of this one, so each task is in exactly one digest. The first look of a repository with no
   `digest.json` sends nothing and writes the newest Monday 08:00 as done, at that moment
   (decision 24), so the next Monday's digest covers the 7 days from it.
   The digest reads the `task.json` of each task in the state folder whose `landing.merged.at` is
   in that window, on that repository's checkout, so only the tasks of that machine: the pull request's title, number and link, who merged it and through what
   (`Merged.by` and `Merged.via`), and the one-line why of the newest read of the merged head
   with a verdict, `merge` or `call` (`merged_read.followed` takes only `merge`, so the digest
   does not use it). The line states only what the records hold: who merged and through what
   from `Merged`, then the read's verdict as the read's own words, never as an act ("merged by
   the owner through the board; the merge agent's read said merge: WHY"), so a merge he made
   after "I review this one" on a read that said merge is said as his. A merge with no read of
   its head on record says "no read of the merge agent on record". A unit case runs the three
   paths: the agent's merge, his merge after a call, his merge after a read that said merge.
   These keys stay after the prune (`store/retention/rules.py`, `cleared_landing`); a unit case
   prunes a task with `keep_days = 1` and finds it in the digest. Its subject names the machine
   (`Facts.host`) and the week; its idempotency key is the repository and the Monday, so a
   restart that resends gets the first message back. A week with no merge writes the week as done
   and sends nothing. The time comes from the kernel's clock, made local in the add-on and passed
   in, so a unit case runs Monday 2026-12-07 07:59, 08:00 and 08:05 with a restart.
5. **The night's and the retro's message** (criterion 7). A command, `lem proposals tell`, that
   the retro's session runs after step 6 of `skills/lem/stages/learn.md`, after its reviewer or
   when no reviewer started. It takes no day: it tells each record of `night/` and `retros/`, of
   any day, whose proposals all have a verdict, with each proposal that no `told/` record names
   yet, so a
   night whose verdict came a day or two later, or after a reviewer that failed, is told by the
   first retro after its verdicts; a send the Inbox refused writes no `told/` record, and the
   next retro sends it again. For each such record it writes
   `state/told/KIND-DAY-N.md` (`night-2026-12-06-1.md`, `retro-2026-12-07-1.md`; N counts the
   sends of that record, since a night or a retro may add to a day after a run already there,
   `adding.appended`), one heading for each proposal with its name (`night of DAY #N`), its text,
   the reviewer's verdict (refuted with the reason, or filed) and the item's file, and sends one
   Inbox message with that file attached through the Plannotator port
   (`ports/plannotator_inbox.py`). It records the message, its thread and the proposals' numbers
   in `state/told/KIND-DAY-N.json`. The send's idempotency key is `KIND-DAY-N` of the repository,
   and a told `.md` with no `.json` is sent again as it is, with the same key: a send whose reply
   was lost gives back the first message (`plannotator inbox --help`, `idempotency_key`), the
   proposals in that file are told, and a proposal added to the day later goes in send N+1. A
   told file is written once, before its send, and never again, so the file on disk is the version the Inbox kept and every line of a note points into
   it. The headings in it are Lem's only: the proposal's own text goes in as a quote, `> ` before
   each of its lines, so a heading of its Markdown is no heading of the file, and the note's
   proposal is the nearest Lem heading at or above its line: a note on a heading is a note on that
   proposal (criterion 8; a unit case of the pure mapping holds it). Both files are in a folder of their own: `days.every`
   reads every `*.json` of `night/` and `retros/` and refuses a name that is not a day, in this
   release and in the release before, and `night/DAY.md` is the night report already
   (`app/owner/listing.py`, `night_report`). No reader of the release before opens `told/`. A
   record with no proposal, or one whose proposals have no verdict yet, sends nothing and says
   why. `night.md` and `learn.md` name the step.
6. **The owner's notes come back** (criterion 8). The board server's Inbox look takes the notes
   before its early return when nothing waits (`workspace.tick`), beside task 4's digest, so a
   quiet repository with no wait, entry or ask takes them too. It reads by its id, with
   `read_thread`, each thread of a `told/` record that still has an undecided item, of any age:
   no list of threads, so no limit of 20 hides one, and the reads are bounded by the open items.
   `lem proposals list` runs the same import first, so the retro's step 1 reads every note sent
   before it. The cursor in `state/notes.json` spares the reads of replies already taken. It
   takes each of
   the owner's notes on a line of the attached file: the heading above that line names the
   proposal, and the proposal's name finds its item by the item's `proposals` front matter, never
   by its file name (`tests/unit/landing/test_merged_item.py` shows names come back). The note
   goes into the item file under `## The owner's notes`, with its day and its identity: the id
   of the reply it came in with its place in the file (the line and the words it marks), so two
   notes of one reply on proposals that passed into one item (`planning.passed_items`) are both
   kept. The import reads and writes the item under `proposals.lock`
   (`store/reviewer_items.held`), as a drop and a removal do, writes no note whose identity the
   item holds already, and writes nothing when the item is gone (dropped, removed or started
   meanwhile), with one line in the server's log. So a stop between the note's write and the
   cursor's write gives no second note, and a drop wins over a note that came at the same time;
   the cursor only spares the reads. The board's Backlog view
   shows that part on the item, and `lem proposals list` gives it to the next retro, whose
   `learn.md` step 1 reads it. The form in which an annotation on a file comes back in the reply
   is read from Plannotator's own docs or source, and the parser fails loudly on another form
   (`model/asks/feedback.py` is the parser of the replies today). No test sends a message to a
   real Inbox: the fake of the port (`tests/fakes/plannotator.py`) holds the reply.
7. **The docs** (criterion 11, and what tasks 1 to 6 make false). `docs/phone.md` (steps 7 and 8,
   the notification sentence, "The key and the devices"); `docs/settings.md` (the line of
   `push-key.pem` and `push.json`; `branch.explainer`; `state/digest.json` and the notes files
   where the other state files are listed); `docs/rulings/history.md` (", and pushes" and the cite
   of `test_push.py` in its line of 2026-11-20); `docs/when-lem-needs-you.md` (the phone
   notification, the merge message's pictures and page, the digest, `plannotator review PR_URL`
   for the read of the diff); `docs/merge.md` where it says what reaches him; `docs/install.md`
   (the explainer skill's line); `docs/backlog/add-ons-after-the-core.md` (the candidates
   "Review" and "Digest" go, the others stay); `git rm` of
   `docs/backlog/the-push-record-in-lem-s-home-passes-no-test-fence-of-its-own.md`;
   `skills/lem/stages/breaker.md` (the push to his phone); `AGENTS.md` (`pywebpush` out of the rule
   of the app and Pillow in it, "Web Push" in the adapters).

Tasks 1 and 2 touch no common file, and run at one time. Task 3 builds on task 2's message, and
task 6 on task 5's records; task 4 and task 5 touch no common file but `addons/inbox/schedule.py`,
so they run one after the other. Task 7 is last.

## Plan talk

Who argued the plan:

- The reviewer: Codex, GPT 6.2 Sol at high (its pane's status line), the seat `codex/gpt-6.2-sol:high`
  of `.lem/settings.toml`; another family than the defender. It sat alone, from its list to its
  last word.
- The defender: Claude Code, Opus 5.5 at high (its pane's status line).

8 turns, 15 questions in the reviewer's first list, one more raised after it. Agreement carries no
authority: the review before the pull request reads each settled position as a claim.

The list, as the reviewer numbered it:

1. **The told records break the proposals' reader.** Settled: `state/told/` is outside both globs
   of `addons/proposals/days.every`, and `night/DAY.md`, the night report
   (`app/owner/listing.night_report`), keeps its path (repair 5a0b65ca3, at the cause). Settled by
   the two, not checked by the review.
2. **An explainer step blocks the owner's merge.** Settled: the page is no step of the landing;
   `phases.due` names his merge as today, and `merge_step.allowed` takes it (repair 25829c567, at
   the cause). Settled by the two, not checked by the review.
3. **A pending send that the Inbox refuses for an attachment is retried for ever.** A design
   choice. The plan: the first payload and key are retried, as `rules.pending` does today (repair
   821452e73, which removed the rebuild after a refusal); no file of an open task's pending
   payload goes (`app/landing/mergeread.py`: the read's own file; task 3: a page for each tip;
   `store/retention/rules.call_of`). The reviewer: the Inbox also refuses a file it cannot read or
   one that changed while it read it (Plannotator 0.29.18, `packages/shared/inbox/attachments.ts`,
   `recordInboxAttachments`), which task 2's checks do not see, and the retry then keeps that
   payload. Decided after the talk: below, "Decisions of the ladder".
4. **A late page withdraws the question and its saved pick; a page of tip A reaches tip B.**
   Settled: the `Wait` gets no key; the hold makes no `Wait` while the page is owed; the page and
   its record are under `explainer/TIP/` and `--made` takes `--tip` (repair 35ce1b10e, at the
   cause). Settled by the two, not checked by the review.
5. **A merge with no session sends the note alone.** Settled: `prepare` and `words_of` take the
   parts for every merge wait; the stopped note keeps today's rule (`source.eligible_rows`)
   (repair 9de77e93d). Settled by the two, not checked by the review.
6. **No builder job may write the page.** Settled: a job of `prompts/landing.md`, named in the
   builder's job line, with its one write named (repair 62d89f753, at the cause). Settled by the
   two, not checked by the review.
7. **One digest for each repository against "each machine" of criterion 5.** Settled by
   refutation: the ruling "One Lem for one repository", and part 6 of
   `docs/plans/2026-12-03-lem-on-plannotator.md` ("two checkouts of one project give two
   messages"). Settled by the two, not checked by the review.
8. **A merge on GitHub before Monday 08:00 that Lem records after it.** A design choice. The plan:
   the digest waits for the server's look at GitHub that began after 08:00, and its window runs
   from the last digest's moment (repair 6d932b7f7 and 4c474337a, after a refutation; a layer over
   "the digest reads `Merged.at`", which cites `model/landing/reconcile.made`). The reviewer:
   `board/duties/forge.tick` makes no look with no pull request to watch, so the wait can stop a
   digest, and `forge_look.written` comes before `observed` records the merges, so the look's
   moment does not show them recorded. Decided after the talk: below.
9. **The digest's line for a read that called the owner.** A design choice. The plan: the newest
   read of the merged head, merge or call, with who from `Merged` (repair 059c7ffc4, at the
   cause). The reviewer: after "I review this one" on a read that said merge, the line says "the
   merge agent merged it" beside `Merged.by = owner`
   (`tests/unit/landing/test_owner_review.py`). Decided after the talk: below.
10. **Which records the retro tells.** A design choice. The plan: every judged record with a
    proposal no `told/` record names (repair 7cb05fe61, at the cause). The reviewer: no stable
    key for a told send, so a send whose reply was lost posts again, and the batch can change
    before a retry. Decided after the talk: below.
11. **When the notes reach the next retro.** A design choice. The plan: the notes look runs
    before the early return and reads told threads by `last_person_at` (repair bc5b5f538, a layer
    over "the server takes the notes back", which cites criterion 8). The reviewer: the list
    gives 20 threads by default and can miss a told thread after a long stop; a note seconds
    before a retro's step 1 misses that retro. Decided after the talk: below.
12. **Which version of the file names the proposal.** A design choice. The plan: one told file
    for each send, written once, the proposal's text quoted, the nearest Lem heading above the
    line (repair ae7e5ec1a, at the cause). The reviewer: a note on the heading of proposal 2 goes
    to proposal 1. Decided after the talk: below.
13. **A second note or a dropped item after a stop.** A design choice. The plan: the reply id in
    the note and `proposals.lock` over the item (repair 5ba747b32, a layer over "the note goes
    into the item file", which cites criterion 8). The reviewer: one reply with notes on two
    proposals that passed into one item skips the second. Decided after the talk: below.
14. **A picture the Inbox will not show has no Missing line.** A design choice. The plan: the
    Inbox's eight kinds, and a Missing line for a picture over 10 MB (repair 3b7c84909, a layer
    over "Pictures go in the text", which cites `plannotator inbox --help`). The reviewer: a
    picture over 50 megapixels; the Inbox's own line is in the tool's result, not in his message
    (`packages/server/inbox-mcp.ts`, `imagesNotShownText`), and `Sent` drops it. Decided after the
    talk: below.
15. **An older app refuses `branch.explainer`.** A design choice. The plan: the key in the
    developer's own files only (repair 8451f1586, at the cause), and the older app's refusal is
    loud with its fix (`settings/files.keyed`). The reviewer: an old app with its old plugin, or a
    plain shell, passes the version guard, and the plan still says only the new app reads the
    file. Decided after the talk: below.

Raised, not argued:

- 16. A digest send or a note parse that raises before the reconciliation can skip the merge
  questions of that workspace for that look: tasks 4 and 6 put new work before the early return
  of `addons/inbox/workspace.tick`, and `addons/inbox/schedule.cycle` catches after it.

Mechanisms the repairs added, with the decision each sits on and the reviewer's word:

- The hold of the merge question while the page is owed (question 4): on "The task's session makes
  the page, the server waits for it", which cites `harness/claude-code/ask-merger.md`; the
  reviewer: closed, at the cause.
- The wait for the look at GitHub after Monday 08:00 (question 8): a layer over "the digest reads
  `Merged.at`", which cites `reconcile.made`; it held.
- The list of threads in each look (question 11): a layer over "the server takes the notes back",
  which cites criterion 8; it held.
- The reply id in a note, under `proposals.lock` (question 13): a layer over "the note goes into
  the item file", which cites criterion 8; it held.
- The size check of a picture (question 14): a layer over "Pictures go in the text", which cites
  `plannotator inbox --help`; it held.

No addition was refused as unpriced.

What changed in the plan, by task:

- Task 2: the message takes the Inbox's eight picture kinds and a Missing line for a picture over
  10 MB (14); a pending send keeps its first payload and key (3); a merge with no session gets its
  parts through `prepare` and `words_of`, and the stopped note stays (5).
- Task 3: the key only in the developer's own files (15); no step of the landing (2); the brief a
  job of `prompts/landing.md` (6); the page and its record under `explainer/TIP/`, `--tip`, and a
  hold that makes no `Wait` (4).
- Task 4: the digest waits for the look at GitHub after 08:00 and runs from the last digest's
  moment, and its chart follows (8); its line reads the newest read of the merged head, merge or
  call (9).
- Task 5: the files in `state/told/` (1); the retro tells every judged record (10); one file for
  each send, written once, the proposal's text quoted (12).
- Task 6: the notes look before the early return, by `last_person_at`, of any age (11); the reply
  id and the lock (13).
- Decisions: "The task's session makes the page" and "New state goes in new files" follow.

Decisions of the ladder: each design choice went to the question gate, a fresh judge for each, and
the gate settled all nine; no one went to the personas. Each is in `lem decisions list
merge-messages-in-inbox-no-web-push` by its number, and in the task above.

- Question 3 (decision 18), checkable by criterion 4: a lost reply keeps the retry of the first
  payload and key; an Inbox refusal that names an attachment leaves that part out with its Missing
  line, under a new key (task 2).
- Question 8 (decision 16), checkable by `board/duties/forge.tick`: no wait for a look at GitHub;
  the digest goes at the first Inbox look after Monday 08:00, of the tasks recorded since the last
  digest (task 4).
- Question 9 (decision 11), checkable by criterion 5 and `test_owner_review.py`: the line says who
  merged and through what from `Merged`, then the read's verdict in its own words (task 4).
- Question 10 (decision 12), checkable by the Inbox's `idempotency_key`: the key `KIND-DAY-N`, and
  a told file with no record is sent again as it is (task 5).
- Question 11 (decision 13), checkable by criterion 8: each told thread with an undecided item is
  read by its id, and `lem proposals list` runs the same import first (task 6).
- Question 12 (decision 10), checkable by criterion 8: the nearest Lem heading at or above the
  note's line (task 5).
- Question 13 (decision 14), checkable by criterion 8 and `planning.passed_items`: the reply id
  with the note's place is the note's identity (task 6).
- Question 14 (decision 15), checkable by criterion 4: Lem reads each picture's pixel size with
  Pillow, a new dependency, and writes the Missing line over 50 megapixels (task 2).
- Question 15 (decision 17), cheap: the key stays in the developer's own files only (task 3, no
  change).

## Decisions

- **The review stays an attachment.** Criterion 1 says the message "holds" the review, and his
  case shows it beside the pictures. In the text, its Markdown could close or open a question
  block (`payload.py`'s note): an attachment is shown and keeps the question whole.
- **Pictures go in the text, not in `attachments`.** The Inbox shows a picture of the text and
  never refuses the send for it; one refused attachment refuses the whole send
  (`plannotator inbox --help`, 0.29.18). This is what keeps criterion 4 for 64 pictures, and the
  `Before:`/`After:` lines are the Inbox's own side by side.
- **The task's session makes the page, the server waits for it.** The merge agent has no write
  tool (`harness/claude-code/ask-merger.md`), and the server runs no agent. A page made after the
  send does not go: a new file changes no `Wait`, and a `Wait` that changed with it would
  withdraw the question he may have picked on. The hold keeps one message with the page; its
  limit keeps criterion 4. The 20 minutes are a guess.
- **"Every merge that is his" is the rule of the page.** A careful change alone is not the owner's
  merge (`model/landing/merge.py`, "A careful request is no reason by itself"), and this task
  does not change who merges: the page goes with each merge question, whatever its reason.
- **One digest for each repository a server shows.** The Inbox files a message under its project
  (`project_path`), and Lem is one Lem for one repository (the ruling). A machine with one
  repository sends one digest; the subject names the machine.
- **A Monday the server missed sends late, once.** Criterion 5 does not say; the first look after
  08:00 in that week sends it. A week the server never ran in sends no message of its own: its
  merges go in the next digest, whose window starts at the last digest's moment. The first look
  of a repository with no `digest.json` sends nothing and marks the newest Monday 08:00 done
  (decision 24).
- **The digest reads `task.json`, not the review file.** The review file goes with the prune;
  the record keeps the pull request and the read's why (`cleared_landing`). That is criterion 6.
- **The example's day of criterion 5 stays as he approved it.** 2026-12-08 is a Tuesday; the rule
  is Monday 08:00, and the tests use Monday 2026-12-07. A change of the text would make the pull
  request not green for a typo of an example.
- **The night's message goes from the retro.** The reviewer reads the night's proposals in the
  next morning's retro (`skills/lem/stages/night.md`), and criterion 7 sends after that read.
- **New state goes in new files.** `digest.json`, the folder `told/` and `notes.json` are new, so
  the release before reads every file it read before, and finds no new file in a folder it reads
  whole (`days.every` globs `night/*.json` and `retros/*.json`); the `Wait` and the Inbox's
  record keep their form (the two-release rule).
- **The files of Web Push in Lem's home stay where they are.** `push.json`, `push-key.pem` and
  `push.lock` are the developer's machine's; Lem deletes nothing in his home, and nothing reads
  them after this task. A phone's old worker gets no push, and has no fetch handler.
- **`RESERVED` keeps `push` and `sw.js`.** A workspace once named `push-2` keeps its address.

## Not verified

- How long the skill takes to make a page: the 20 minutes are a guess until a real merge of his
  shows it.
- How the Inbox draws 32 pairs in one question: the help shows one pair and says several places
  repeat the lines; no test opens a real Inbox.
- That an old phone's worker goes away by itself after `/sw.js` answers 404.
