# The New task form is an overlay over the board, and it takes the owner's screenshots

careful: yes, because the start act writes the owner's files into the task's folder beside `task.json` and writes the first record with an ask that names them: "Lem writes over something of the developer's" and "A task's record is lost or wrong" are both in reach of task 1.

## Acceptance criteria

Size: full, because the form moves into an overlay, the start act takes files, and the board's script keeps them through a refresh.

1. "+" in the header and the key N open the New task form as an overlay over the view on the screen, and the board has no separate New task page: on the "Backlog" view, a press of N shows the form over the backlog list.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_n_opens_the_overlay_over_the_backlog_and_each_way_out_keeps_the_view_and_words` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
2. On a computer the overlay is a centered box over the dimmed board, in the board's Linear-like look, with its label above a text box as wide as the box: at a width of 1440 pixels the label "What should Lem do?", the text box and the buttons are one column, not one row as in `new-task-form.png`.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_on_a_computer_the_overlay_is_one_column_in_a_box_over_the_dimmed_board` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
3. At a phone width the overlay fills the screen, and the keyboard does not hide "Start the task": at 390 pixels with the keyboard open, the button is in view.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_on_a_phone_the_overlay_fills_the_screen_and_start_is_in_its_top_bar` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
4. Esc, "Cancel" and a click outside the box close the overlay on the same view, and a click outside keeps what the owner typed.
   1. The owner opens the overlay on "Waits for you" and types "the card cuts its title".
   2. He clicks outside the box. The overlay closes on "Waits for you".
   3. He presses N again. The text box holds "the card cuts its title".
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_n_opens_the_overlay_over_the_backlog_and_each_way_out_keeps_the_view_and_words` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_escape_closes_the_overlay_and_leaves_the_task_panel_under_it` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
5. An image that the owner pastes, drops or picks shows as a preview with an "×" under the text box, and the "×" removes it: he pastes two screenshots, sees two previews, presses "×" on the first, and one stays.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_a_pasted_dropped_or_picked_image_shows_a_preview_and_its_x_removes_it` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
6. "Add image" opens the phone's photo picker, and a photo picked there arrives as an image the form takes: on an iPhone, a photo from the library shows as a preview.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_a_pasted_dropped_or_picked_image_shows_a_preview_and_its_x_removes_it` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
7. The images in the form stay through the board's own refresh, as the typed words do: while the overlay holds one screenshot, another task moves on the board, and the preview is still there.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_the_images_and_words_stay_through_the_boards_refresh` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
8. After "Start the task", each image is a file in the new task's `media/` folder, named by Lem, and the task's ask names each file, so the task's session reads it.
   1. The owner types "the card cuts its title" and pastes two screenshots.
   2. He presses "Start the task".
   3. The task folder holds `media/image-1.png` and `media/image-2.png`.
   4. The ask reads "the card cuts its title", then a line that names `media/image-1.png` and `media/image-2.png` in the task directory.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_start.py::test_a_start_with_two_screenshots_saves_each_in_media_and_its_ask_names_them` in `tests/unit/board/acts/test_start.py`, `tests/unit/board/acts/acts.py` and `tests/unit/board/acts/conftest.py`
9. The name of an image file never comes from the upload: a screenshot sent with the file name `../task.json` is saved as `media/image-1.png`, and `task.json` of the task stays as Lem wrote it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_start.py::test_the_name_of_an_image_never_comes_from_the_upload` in `tests/unit/board/acts/test_start.py`, `tests/unit/board/acts/acts.py` and `tests/unit/board/acts/conftest.py`
10. The form takes PNG, JPEG, GIF and WebP, and refuses any other format with one line that names it: a pasted `notes.pdf` gets "PDF is no image the board takes: PNG, JPEG, GIF or WebP", and nothing starts.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_start.py::test_a_pdf_is_refused_with_its_format_named_and_nothing_starts` in `tests/unit/board/acts/test_start.py`, `tests/unit/board/acts/acts.py` and `tests/unit/board/acts/conftest.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_another_format_is_refused_at_once_with_the_line_that_names_it` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
11. The words stay required: a start with a screenshot and an empty text box is refused with the line that the words are needed, and the screenshot stays in the form.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_start.py::test_a_start_with_an_image_and_no_words_is_refused_with_the_words_line` in `tests/unit/board/acts/test_start.py`, `tests/unit/board/acts/acts.py` and `tests/unit/board/acts/conftest.py`
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_a_start_with_an_image_and_no_words_comes_back_with_the_line_and_the_draft` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
12. The task's Overview on the board shows each image of its `media/` folder: the task of criterion 8 shows both screenshots, the WebP one too.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/service/test_routes.py::test_the_overview_shows_each_image_of_the_tasks_media_and_the_board_serves_it` in `tests/unit/board/service/test_routes.py`
13. After "Start the task" the overlay closes, and the new task shows on the view the owner was on: he starts it from "Tasks", and its card comes into the column of who acts on it.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_new_task.py::test_start_the_task_closes_the_overlay_and_the_new_task_shows_over_tasks` in `tests/browser/test_new_task.py`, `tests/browser/board_ui.py`, `tests/browser/chromium.py`, `tests/browser/test_close_refresh.py`, `tests/browser/test_keys.py`, `tests/browser/conftest.py` and `tests/browser/server.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/acts/test_start.py::test_a_start_of_the_overlay_opens_the_task_over_the_view_it_came_from` in `tests/unit/board/acts/test_start.py`, `tests/unit/board/acts/acts.py` and `tests/unit/board/acts/conftest.py`

## How it works

A start with images goes through these checks, in this order. No record is written before the
last check passes and every image is on the disk whole, and an image file reaches only the folder
of the task the act just made, before that task's session opens.

```mermaid
flowchart TD
  A["The owner presses Start the task"] --> B{"Words with a plain letter or digit?"}
  B -->|"no"| R1["Refused: the words are needed. The overlay stays open with its images"]
  B -->|"yes"| C{"Each image is PNG, JPEG, GIF or WebP by its first bytes?"}
  C -->|"no"| R2["Refused: one line names the format. Nothing starts"]
  C -->|"yes"| D{"Ten images or fewer, each and the request within its size?"}
  D -->|"no"| R3["Refused: one line says the limit. Nothing starts"]
  D -->|"yes"| S{"Each image written whole into a folder of this start under incoming/?"}
  S -->|"no"| R4["Refused: one line says the images did not save. The folder goes. Nothing starts"]
  S -->|"yes"| E["Lem opens the task. Its ask is the words, then a line with media/image-1.png and the rest, each with a digest of its bytes"]
  E --> F{"A new task, the same start again, or the same words with other images?"}
  F -->|"other images"| R5["Refused: the task holds other words already. The overlay stays open with its images"]
  F -->|"the same start again"| G["The task's page, as today. The folder of this start goes"]
  F -->|"a new task"| H["Each image gets a second name, media/image-N, never over a file that is there"]
  H --> J["The task's session opens and reads the ask"]
  J --> I["The overlay closes. The task opens over the view the owner was on"]
```

## Tasks

1. **The start act takes images.** The start act (`start.endpoint`, which both `WORKSPACE/start`
   and `WORKSPACE/tasks` reach in `acts/routes.py`) reads its form by the request's content type.
   A `multipart/form-data` form, which the overlay posts, has the field `words`, the field `in`
   and up to ten files in the field `images`, read through Starlette's own form parser and the
   library it needs for multipart, `python-multipart`, added to `pyproject.toml` and `uv.lock` (no
   parser of Lem's own). An `application/x-www-form-urlencoded` form goes through `given.given`
   as today: the Backlog's "Start a task" (`views/backlog/holds.py::start`) posts its `item` field
   that way to `WORKSPACE/tasks`, and it keeps that form, its rule and its test unchanged. Every
   other act keeps `given.given` and its 12288-byte urlencoded form as it is. A file part with an
   empty file name and no bytes is no image: it is what a browser sends for an empty file input
   (the overlay with no image, or after "×" on the last preview), and the act drops it before any
   check, so a start with words alone takes the words path. The act refuses, with one line and
   before any record is written: an image whose first bytes are not PNG, JPEG, GIF or WebP (the
   line of criterion 10, with the format named from the file's first bytes, its type or its
   extension, in that order, else "This file"), more than ten images, one image over its size,
   read from each upload's own size (`UploadFile.size`) after the parse, since the parser's
   `max_part_size` holds only the fields that are no file, and a request with no
   `Content-Length` or over its size (see "Decisions"). The words
   keep their rule and their refusal (`starting.words_of`). Each image takes the name
   `media/image-N.EXT`, N from 1 in the order the form sent them, EXT from the format its first
   bytes show (`png`, `jpg`, `gif`, `webp`), never from the upload's name or type. The ask is the
   words as `words_of` makes them today, then a new line that names each file with its path in the
   task directory and the first 12 hex digits of the SHA-256 of its bytes after it, as
   `media/image-1.png (sha256 1a2b3c4d5e6f)` (criterion 8, step 4). The digest makes the ask the
   start's whole content, so that `open_again.again`, which judges a repeat by the ask, takes a
   double tap or a resent form with the same files as the same start, and refuses the same words
   with other images ("task-exists") while the first start waits for its fetch
   (`app/tasks/open.py::published`, before the claim lock): that start comes back refused with its
   words and images, never as "on record already" without them. The images reach the disk before any record: after the
   checks and before `start.task_of`, the act writes each one whole (`kernel/files.py`,
   `write_whole`) into a folder of this start alone, `incoming/TOKEN/` in the workspace's state
   folder (`places.state_of`; TOKEN is random), on the same disk as the task folders. A write that
   fails there (a full disk, a read error of the upload) refuses the start with one line, removes
   that folder, and writes no record. When `opened.opened` made a new task (`made`), the act gives
   each staged file its name in the task's folder, `media/image-N.EXT`, with `os.link`, which
   writes no data and never replaces a file that is there, and then removes the staged folder; all
   of it before `start.session_said` opens the task's session, so the session never reads an ask
   whose files are not there. When the open found the same start again (`made` false), or refused
   (other images under the same words, a branch origin has), the staged folder goes and nothing is
   linked. A link that fails (a file of that name is there) is no silent
   loss: the note says which files did not reach the task's folder. A stop of the server between
   the record and the links leaves the record naming files that stay under `incoming/`; that window
   holds no write of data, and no sweep of `incoming/` is planned. The format check is one function that the read of a
   picture (`board/taskfiles.py`, `format_of`) and the act share. Serves criteria 8, 9, 10 and 11
   (the server's half). Files: `pyproject.toml`, `uv.lock`, `src/lem/board/acts/start.py`,
   `src/lem/board/acts/starting.py`, a new module beside them for the images (its name is the
   builder's), `src/lem/board/taskfiles.py`, `tests/unit/board/acts/test_start.py` and a test file
   for the new module.
2. **The Overview shows the owner's images.** The task's Overview shows each picture of its
   `media/` folder that no before-and-after pair of `panel/shots.py` shows already, under the
   request, each opening at full size as a shot does, through the media address the panel uses
   today. A WebP shows like a PNG. Serves criterion 12. Files: `src/lem/board/views/panel/`
   (`overview.py`, `asked.py` or a new card module, as the builder finds the request's card),
   `src/lem/board/inputs/task/`, the template of the card under `src/lem/board/templates/task/`,
   `skills/lem/assets/board.css` (only the card's rules), and their unit tests.
3. **The overlay.** The page frame renders the New task overlay once on every view where the page
   may act, as it renders the search box (`page.html`, `frame.search`). The `/new` page and its
   view go (`new.html`, `views/activity/new_task.py`, `"new"` in `pages/routes.py` and
   `views/viewed.py`), and the address `WORKSPACE/new` answers a redirect to the Tasks view with
   the overlay open, since an open tab on the phone may hold it. "+" in both bars and the key N
   open the overlay (`data-hotkey="KeyN"` stays on "+"). A new Stimulus controller in
   `tools/board-kit/controllers/` holds it: Esc, "Cancel" and a click on the dimmed board close it
   and give the focus back; it keeps the words through a close (criterion 4) and through a
   refresh; it takes an image pasted into the box, dropped on the overlay or picked with "Add
   image" (`<input type="file" multiple accept="image/png,image/jpeg,image/gif,image/webp">`),
   holds the images in that input's `files` (a `DataTransfer`), so the form posts them with no
   script of its own, and shows a preview with an "×" for each. It refuses another format at once
   with the line of criterion 10, and the server refuses it again. The part that holds the input
   and the previews is `data-turbo-permanent` with an id of the workspace, as the search field is,
   so a morph and a visit keep it (criterion 7). The form is `enctype="multipart/form-data"`,
   posts the view it was opened on as `in`, and after a start the overlay is closed and empty and
   the task's page stands over that view (criterion 13, `back.to_task`). A refused start brings the
   owner back to the same view with the overlay open, the refusal's line in it and his words and
   images still there (criterion 11). Both answers are a 303 that Turbo follows as a success
   (`back.to_task`, `back.to_view`), and the permanent part outlives both visits, so the address
   tells them apart: a refused start comes back to the view with `new=open` beside the note
   (`back.to_view` takes that key for this act), the frame renders the overlay open with the
   note in it when the address holds `new=open`, and the controller, after its own form's
   `turbo:submit-end`, keeps the words and images when the page it lands on holds `new=open` and
   empties them (words, files, previews) when it does not. Every refusal of the start takes that
   way, also one of the parser: the act catches the error of Starlette's multipart parse (too
   many files, a body it cannot read), which Starlette's `Request.form` would otherwise answer as
   a plain 400, and refuses with its own line as for any other check. While the overlay is open,
   its controller reads the keys on `window` in the capture phase, as `search.js::key` does:
   Escape closes the overlay and gives the focus back, also when the focus is on a button of it,
   and a key the overlay takes stops there, so `hotkeys.js` does not click the task panel's close
   link (`templates/task/head.html`, `data-hotkey="Escape"`) or another hot key behind it. The look follows Linear's "New issue": on a computer a box
   of about 640 pixels, centered in the upper third, over a dimmed board, the label above a text
   box as wide as the box, the previews under it, a bottom row with "Add image" on the left and
   "Cancel" and "Start the task" on the right; at 700 pixels and less it fills the screen
   (`100dvh`), with "Cancel" and "Start the task" in a bar at its top, so the keyboard cannot cover
   them. Only `lem.css` tokens and `board.css` rules: no style of its own. The builder rebuilds
   `skills/lem/assets/vendor/board-app.js` with `npm --prefix tools/board-kit run build -- --keep-icons`.
   The browser tests that visit `/new` (`tests/browser/test_kept.py`, `test_room.py`,
   `test_type.py`, `test_close_refresh.py`, `today/taps.json`) and the unit tests of the old page
   (`tests/unit/board/views/test_activity.py`, `tests/unit/board/pages/test_sections.py`,
   `test_routes.py`, `views/test_pages.py`) change with it. Serves criteria 1 to 7, 10 and 11 (the
   page's half) and 13. Files: `src/lem/board/templates/` (`page.html`, `bars.html`, `forms.html`
   only for a macro the overlay needs, a new template for the overlay), `src/lem/board/views/`
   (`frame/`, `activity/`, `viewed.py`), `src/lem/board/inputs/`, `src/lem/board/pages/routes.py`,
   `src/lem/board/acts/back.py` and `start.py` (the `new=open` of a refused start),
   `tools/board-kit/controllers/`, `skills/lem/assets/board.css`,
   `skills/lem/assets/vendor/board-app.js`, and the tests named. The shared `act` and `box`
   macros and `.act-form` keep their look for the other forms (out of scope, decision 1).
4. **The documents.** `docs/board.md` line 45 says "New task" opens a request page; it says the
   overlay, that the owner can paste, drop or pick a screenshot, the four formats, and where the
   files go. The pictures of `assets/screens/` are checked: one that shows the old page is taken
   again. Serves no criterion. Files: `docs/board.md`, `assets/screens/` only when a picture shows
   the old page.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.2 Sol at high effort (its pane's status line;
seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`); the defender, Claude Code, Opus 5.5 at
high effort (its pane's status line). Two families. 7 turns over 8 questions (the bound is
4 × 8 + 2 = 34). Agreement carries no authority: the review before the pull request reads each
settled position as a claim.

The list, as the reviewer gave it, and how each question ended:

1. **The record is published before the images are written, so a failed write or a stop leaves
   an ask that names a missing file** (`app/tasks/open.py::created`, `store/tasks.py::create`,
   `app/sessions/opening.py::open_session`). Repaired at the root (a7578641): the images are
   written whole into `incoming/TOKEN/` of the state folder before any record, and linked into
   `media/` before the session opens. It held after the repair: a link can still fail, and a stop
   of the server between the record and the links leaves the ask naming files that sit under
   `incoming/`. A design choice:
   - kept: the staged writes and the links after the record, with the gap left (a link that fails
     is in the note; a stop leaves the files whole under `incoming/`). The defender's position: a
     disk with no room for one directory entry a moment after it took the images, and a stop in a
     window of `os.link` calls, are not realistic inputs here, and neither is silent; the decision
     under it, "the ask names the files; the record gets no new key", rests on the two-release
     rule (`AGENTS.md`).
   - reversed: the final paths exist before the record is visible. The reviewer's position: the
     code's own order for a file a record cites is the file first (`kernel/files.py::publish`,
     which the landing uses), and a stop may not leave a permanent reference to a missing file.
     It changes the task's publication path (`lem task open` for every caller, or a write into the
     task's folder before its record, under the claim lock).
   It went to `stages/plan.md`, step 5: the question gate settled it as cheap, and the kept
   decision stands (decision 3 of the record; under "Decisions").
2. **Two starts with the same words and other images, inside the fetch before the claim lock,
   look like one start, and the second one's images are lost** (`app/tasks/remote.py::fetch_warning`,
   `app/tasks/open_again.py::again`). First refuted (a double tap carries the same files), then
   repaired when it held (762df99c): the ask names each file with the first 12 hex digits of the
   SHA-256 of its bytes, so the same words with other images are refused as "task-exists" and
   come back with their draft. Closed, a layer over the decision "the ask names the files; the
   record gets no new key", whose cite is the two-release rule. Settled by the two, not checked by
   the review.
3. **A start with words alone sends an empty file part, which the format check would refuse**
   (Starlette `MultiPartParser.on_headers_finished`). Repaired (876c801e): a file part with an
   empty name and no bytes is dropped before any check. Settled by the two, not checked by the
   review.
4. **The Backlog's "Start a task" posts an urlencoded `item` form to the same endpoint**
   (`views/backlog/holds.py::start`, `acts/routes.py`). Repaired (876c801e): the start act reads
   by content type, and the urlencoded form goes through `given.given` as today. Settled by the
   two, not checked by the review.
5. **Both answers of a start are a 303, and the permanent draft outlives both: what tells the
   controller to clear or keep it, and the parser's own error is a plain 400** (`acts/back.py`,
   Starlette `Request._get_form`). Repaired (459f4691): a refused start comes back with `new=open`,
   and the act catches the parser's error as a refusal. It held once (the event may fire before
   the landed page renders) and was refuted: the controller reads
   `event.detail.fetchResponse.location` of `turbo:submit-end`, the URL after the 303, which
   Turbo sets before any render (`board-app.js`, `FormSubmission.requestSucceededWithResponse`,
   `FetchResponse.location`), never `window.location`. Closed, a layer over the decision "Turbo
   redirects with a permanent draft", whose cite is existing code (every act's 303 in
   `acts/back.py`, the search field's permanence) and criterion 7. Settled by the two, not checked
   by the review.
6. **The 20 MB limit of one image had no check: `max_part_size` holds only the fields that are no
   file** (Starlette `MultiPartParser.on_part_data`). Repaired (876c801e): each upload's
   `UploadFile.size` is checked after the parse, before any write; a request with no
   `Content-Length` is refused. Settled by the two, not checked by the review.
7. **A start from a filtered Backlog comes back without its filter** (`acts/back.py::query_of`).
   Refuted: every act returns with `in` and the note only, and the Backlog's own "Start a task"
   drops the filter today the same way; criterion 13 names the view. Settled by the two, not
   checked by the review.
8. **Escape with the focus on a button of the overlay can close the task panel behind it**
   (`hotkeys.js::key`, `templates/task/head.html`). Repaired (459f4691): the overlay's controller
   reads the keys on `window` in the capture phase while open, as `search.js::key` does. Settled
   by the two, not checked by the review.

Mechanisms the repairs added:

- the staging folder `incoming/TOKEN/` and the links into `media/` (question 1): a change of the
  decision "the files are written after the record", which rested only on the planner's choice;
  the reviewer's word: at the cause, and it held as a design choice;
- the digest of each image in the ask (question 2): a layer over "the ask names the files; the
  record gets no new key", cite the two-release rule;
- `new=open` on a refused start, read from `fetchResponse.location` (question 5): a layer over
  "Turbo redirects with a permanent draft", cite `acts/back.py` and the search field's
  permanence.

No question was raised after the first turn. No addition was refused as unpriced.

What changed in the plan, by question and by task:

- Task 1: images staged whole before the record and linked before the session (1); the digest in
  the ask, and the staged folder removed on any refusal (2); the empty file part dropped (3); the
  form read by content type, the Backlog's urlencoded form kept (4); the parser's error as a
  refusal (5); each image's size checked (6).
- Task 3: `new=open` and the read of `fetchResponse.location`, with `acts/back.py` and `start.py`
  in its files (5); the capture-phase keys (8).
- "How it works": the chart has the staging step, the session's open after the links, and the
  refusal of other images under the same words (1, 2).
- "Decisions": a new decision for question 1; the parser, the limits, the format and the ask
  decisions name questions 4, 6, 1 and 2.

## Decisions

- **Starlette's form parser with `python-multipart`, for the overlay's form of the start act
  only** [decided, the lead].
  The ruling "Lem uses the well-known open-source library for a job" and `AGENTS.md` (Starlette for
  the board) name the library way; Starlette's `Request.form` needs `python-multipart` for
  `multipart/form-data` (the scout read `pyproject.toml`: it is not there). The other acts keep
  their 12 KB urlencoded form: a larger body on every act would widen what each act takes for no
  gain. The start act reads by content type, since the Backlog's "Start a task" posts its
  urlencoded `item` form to the same endpoint (plan talk, question 4). Undo: drop the dependency
  and the module; the form posts words only.
- **At most ten images, each at most 20 MB, and the whole request at most 64 MB** [decided, the
  lead]. Unmeasured estimate: a phone screenshot or a photo as JPEG is a few megabytes. The size of
  the request is read from `Content-Length` before the body is read, the count from the files the
  parse gives, and the size of each image from its upload's own size after the parse, before any
  write (the parser's `max_part_size` holds only the fields that are no file: plan talk, question
  6). Undo: change three constants.
- **The format comes from the first bytes, the name from Lem** [decided, the lead]. The upload's
  name and type are not read for the file's name, so `../task.json` cannot reach a path (criterion
  9); the link, which never replaces a name that is there, keeps every file that is there, also in
  a folder that a task of the same slug left. Undo: none needed.
- **The images are on the disk whole before the record, and linked into the task's folder before
  its session opens** [decided, the plan talk, question 1]. The record is published first in
  `app/tasks/open.py` (`created`, `store/tasks.py::create`), and `starting.words_of` refuses a
  second start of a running slug, so an image write after the record that fails would leave an ask
  that names a missing or cut file for good. Staged in `incoming/` of the state folder, a full disk
  refuses the start before any record; the move is a link on the same disk, with no data to write.
  The gap it leaves, a stop of the server between the record and the links, was a design choice
  of the plan talk; the question gate settled it as cheap (decision 3 of the record): no ruling
  covers it, a reversal changes no form of a record, and the images stay whole under
  `incoming/`. Undo: the images get their final names inside the record's publish, in
  `lem task open` (`app/tasks/open.py`, `store/tasks.py`), before `task.json` is written.
- **The ask names the files; the record gets no new key** [decided, the lead]. The ask is the one
  string the session already reads (`Task.ask`), so no form of a record changes and the two-release
  rule is not reached. Each file's line carries a short digest of its bytes, so that the repeat
  test of `open_again.again`, which compares asks, tells the same start from the same words with
  other images (plan talk, question 2). Undo: a later task may add a list of files beside the ask.
- **The phone's buttons sit in the overlay's top bar** [decided, the lead]. Criterion 3 asks that
  the keyboard does not hide "Start the task"; a button at the top cannot be under the keyboard,
  with no script that reads the keyboard's height. Undo: a CSS change.
- **The old `/new` address redirects to the overlay** [decided, the lead]. Criterion 1 removes the
  page; a tab on the phone or the browser's history may still hold its address, and a 404 there
  would be a dead end. The redirect is one route. Undo: remove the route.
- **The Overview shows each picture that no before-and-after pair shows** [decided, the lead].
  Criterion 12 asks for each image of `media/`; a pair that `panel/shots.py` shows already is not
  shown twice.
- **A photo from the iPhone's library arrives as JPEG** [decided, the lead, on the owner's
  interview answer]. An `accept` list without HEIC asks Safari for a compatible format; this rests
  on his answer and is checked only on a phone (below).

## What it will not verify

- What Safari on an iPhone sends for a pasted screenshot and a photo from the library (criteria
  5 and 6): no iPhone is reachable from this session. The browser tests drive Chromium and WebKit
  at phone widths with files and paste events made by the test; the report names this for the
  owner's first try on his phone.
- The open keyboard of criterion 3: no test browser opens a phone's keyboard. The test holds the
  layout that makes it hold: at 390 pixels the buttons are in the overlay's top bar, in view.
- A stop of the board server between the new task's record and the links of its images into
  `media/`: no test stops the server inside that window. The record then names files that stay
  whole under `incoming/TOKEN/` of the state folder, and nothing moves them (decision 3 of the
  record, the question gate's pick).

## The bar

- `tests/unit/board/views/test_activity.py`: its one case of the page `/new` leaves with the page and its module `board/views/activity/new_task.py`, which criterion 1 removes; the form now stands in the frame, `tests/unit/board/views/test_frame.py` holds the action, the box `words` with its id and 5 rows (through `frame.NEW_TASK`) and no form where the page may not act, and `tests/unit/board/pages/test_sections.py` holds the buttons "Start the task" and Cancel; the busy word "Starting…" is now only in `new-task.html`, read by no test.
