# Lem takes the explainer page's picture itself

careful: yes, because Lem itself starts a browser on the developer's Mac, and a defect there reaches the topic "Lem writes over something of the developer's: a file in his home" (his Chrome profile, his login keychain), which task 1 reaches.

## Acceptance criteria

Size: full, because the picture moves from the page's builder into `lem land explainer`, which starts a browser on the developer's Mac, and the standing texts of the page job change with it.

1. The page's picture is made on the first try on every builder seat, one the developer chose or Lem's default: the page's builder starts no browser, and Lem takes the picture of the page in a window of 1440 by 900 when the session hands the page in; the picture shows on the pull request as a comment, as today, and adds no file to the diff.
   1. The developer's settings name the builder seat `claude/opus:high`, so the page's builder runs where no browser starts.
   2. The builder writes the page and its Markdown version, and no picture.
   3. The session hands the page in.
   4. Lem keeps the page and its picture, and the landing goes on to its pull request, whose comment shows the picture.
   5. One page builder ran for that commit.
   - no test: loud: a page with no picture stops the proposal (`explainer_row.unready`, "has no picture that reads"), and every case of `--made` of the unit level and of `tests/journeys/explaining.py` takes its picture through the new path; the one page builder of a commit is a stage file's behavior, whose test is a real task ("Not verified")
2. The picture leaves nothing of the developer's changed: Lem starts the browser that `lem doctor` names in its row `browser` with no window and with a throwaway profile that it deletes afterwards, so the developer sees no keychain prompt, his own browser (open or not), its profile and his keychain do not change, and no browser process of the picture stays after it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_picture_at_made.py` in `tests/unit/landing/test_picture_at_made.py`
3. When the browser is missing, does not start, or does not end within its time limit, Lem keeps no page and says what went wrong: the cause, the browser's own words when it ran, and `lem doctor`, whose row `browser` names the browser it found or the line to install one. The landing then takes today's path for a page that cannot be made: the page is tried once more, and a second failure stops the task with that reason; after the developer puts the browser right, his go on takes the landing on, since each pull request has its page.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_picture_at_made.py` in `tests/unit/landing/test_picture_at_made.py`

## How it works

```mermaid
flowchart TD
  A["The page's builder writes the page and its Markdown version"] --> B["The session runs lem land explainer --made"]
  B --> C{"Lem takes the picture of the page"}
  C -->|"the picture reads as a PNG"| D["Lem keeps the page and its picture, and propose comes next"]
  C -->|"no browser, or it does not start or end in time"| E["Lem keeps no page and names the cause and lem doctor"]
  E --> F{"The first failure of this page?"}
  F -->|"yes"| A
  F -->|"no"| G["The task stops with that reason until the developer says go on"]
```

## Rules and their places

1. **The page's builder writes the page and its Markdown version only; Lem takes the page's
   picture at `--made` of a proposal, and the page of a pull request that Lem 0.4.26 opened
   still gets no picture and starts no browser.** The search: `picture`, `--picture` and
   `screenshot` (with `take-screenshot`) in `src/lem/`, `skills/lem/`, `agents/` and `docs/`,
   kept where they name the explainer page; one layer up, the callers of
   `explainer_made.made` (`explainer_end.recorded`, `explainer_page.ended`) and of
   `explainer_told.round_builder` (`explainer_round`), and the readers of `Owed.picture`
   (`tests/journeys/explaining.py:drafted`). Places:
   - `src/lem/app/landing/explainer_made.py`: `Drafts`, `drafts_of`, `made`, `picture_bytes` (task 1)
   - `src/lem/app/landing/explainer_end.py`: `pinned` (its picture refusal goes), `recorded` (task 1)
   - `src/lem/app/landing/explainer_page.py`: `ended`, the page of Lem 0.4.26, with no picture (task 1)
   - `src/lem/app/landing/explainer_round.py`: `told`, which names no picture path (task 1)
   - `src/lem/app/landing/explainer_said.py`: `Owed.picture`, null for a proposal's page (task 1)
   - `src/lem/app/landing/explainer_told.py`: `round_builder` (its command, `paths` and `why`),
     `kept_told` ("takes a new picture") (task 1)
   - `src/lem/model/landing/explainer_row.py`: `holds`, whose `Due` says "a builder makes them" (task 1)
   - `src/lem/cli/land/explainer.py`: the module docstring, `ONE_END`, `Call.drafts`, the help
     of `--picture` (task 1)
   - `src/lem/cli/doctor/browser.py`: the docstring, which names the builder's call as the
     picture's (task 1, with the finder's move)
   - `skills/lem/prompts/landing-explainer.md`: the brief's "three paths", steps 2, 3 and 4,
     "A page after a repair", "The early page" step 2 (task 2)
   - `skills/lem/stages/land.md`, step 6 (task 2)
   - `skills/lem/harness/claude-code/take-screenshot.md` (task 2)
   - `agents/lem-builder.md`, the line on the writes of the explainer page, only when it names
     the picture; read at 741bf710b it does not (task 2)
2. **A picture that fails at `--made` is a give-up that Lem writes, with the same count as the
   builder's `--missing`: the first leaves the page due, the second holds the task blocked
   with its reason; no message names the builder for a picture of Lem's that failed.** The
   search: `--missing`, `give-up`/`gives up`/`given up`/`gave ... up`, `no builder made`,
   `the builder said`, and `explainer-picture`; one layer up, `explainer_end.ended` and its
   `again` and `blocked`, and the readers of a give-up's why (`explainer_told.after`,
   `explainer_block.block_of`, `propose_picture.refusal`). Places:
   - `src/lem/app/landing/explainer_end.py`: `ended`, `recorded` (task 1)
   - `src/lem/app/landing/explainer_made.py`: `picture_bytes` and its refusal `explainer-picture` (task 1)
   - `src/lem/app/landing/explainer_told.py`: `after`, "the builder gave the page up" (task 1)
   - `src/lem/model/landing/explainer_block.py`: `block_of`, "no builder made the explainer
     page of TIP" (task 1)
   - `src/lem/app/landing/propose_picture.py`: `refusal`, "when the builder said that ... a
     browser is missing" (task 1)
   - `skills/lem/stages/land.md`, step 6 (task 2)
   - `skills/lem/prompts/landing-explainer.md`, step 4 (task 2)
3. **The page's first screen, 1440 by 900, is the picture on the pull request, public in a
   public repository: it shows no secret and no absolute path.** The search: `public`,
   `secret` and `absolute path` in `skills/lem/prompts/landing-explainer.md` and
   `skills/lem/prompts/writing.md`. Place: `skills/lem/prompts/landing-explainer.md`, the step
   where the builder writes the page (task 2), moved from today's step 3.

## Tasks

1. **Lem takes the picture in `--made`.** Criteria 1, 2 and 3. Tests after: the shape of the
   browser's call (where it is found, how it is stopped) decides where its tests belong.
   - `src/lem/app/landing/explainer_made.py`: `made` takes a word from its caller whether the
     page gets a picture. With it, `made` folds the page, writes the folded page to a file of
     its own in `explainer-draft/` (never under `explainer/`), takes the picture of that file
     with the browser, and then writes the page and the picture whole, as today. A picture a
     builder of an older standing text still wrote to the draft's path is no input: the
     picture is always of the page Lem keeps.
   - The callers: `explainer_end.recorded` (a proposal's page) asks for the picture;
     `explainer_page.ended` (a pull request that Lem 0.4.26 opened) does not, so that path
     starts no browser and keeps no picture, as today. `explainer_end.pinned` loses its refusal
     "the page of a proposal needs its picture".
   - The browser's call, in an adapter of its own in `src/lem/adapters/` (the app layer may
     not import `lem.cli`): the program the row `browser` of `lem doctor` finds
     (`src/lem/cli/doctor/browser.py`, `programs`), so the finder moves to the adapters layer,
     taking the apps folder, the home and the environment in place of the doctor's `Look`, and
     the doctor's row reads it from there; the call of
     `skills/lem/harness/claude-code/take-screenshot.md` (`--headless=new`,
     `--use-mock-keychain`, a throwaway `--user-data-dir`, `--hide-scrollbars`,
     `--window-size=1440,900`, `--force-device-scale-factor=2`, `--screenshot=PATH`, the
     page's `file://` address), no `--virtual-time-budget`; the program starts as the leader of
     a process group of its own (`kernel/procs.py`, `start_group`); in every end, an exit with
     a picture, an exit with an error and the time limit, the whole group is stopped and waited
     for (`stop_group` with `whole_group`, then `group_gone`) before the profile folder is
     removed, so a helper that outlives the leader does not hold the profile.
   - A picture that fails (no browser found, the browser did not start, it did not end within
     the limit, a helper of it did not end, or its file does not read as a PNG) keeps no page:
     `made` writes nothing before both are ready, as today. `explainer_end.ended` then writes
     the end as a give-up, as `--missing` does, with the why: the cause, the browser's last
     words when it ran, and the fix (`lem doctor`, row `browser`); so `written`, `again` and
     `blocked` count it, the first leaves the page due and the second holds the task blocked
     with that why. The command prints the give-up's envelope, as `--missing` prints it.
   - The words that tell who failed (rule 2): `explainer_told.after`,
     `explainer_block.block_of` and `propose_picture.refusal` say that the page or its picture
     could not be made, with Lem's cause, and name no builder where Lem's picture failed. Only
     the words of a value change: no record changes form.
   - `src/lem/app/landing/explainer_round.py`, `explainer_said.py` and `explainer_told.py`:
     the builder's `Next` names no picture: its command has no `--picture`, its `paths` hold no
     picture path, and its `why` says that the builder writes the page and its Markdown
     version and that `--made` takes the picture; `kept_told` loses "takes a new picture".
     `Owed.picture` stays in the form, null for a proposal's page, as it is null for a page of
     Lem 0.4.26 today. With no picture path in its brief, a builder that still reads an older
     standing text takes no picture: that text takes one only "when the brief names a
     picture". Keep `--picture` an option the command takes, with no effect on what Lem keeps,
     so that a line an older session copied still runs (no record changes form).
   - `src/lem/model/landing/explainer_row.py`, `holds`: its `Due` says that a builder makes the
     page and Lem its picture.
   - `src/lem/cli/land/explainer.py`: the docstring, `ONE_END` and the help of `--picture` say
     that Lem takes the picture and that the option is no longer read.
   - The existing cases: `tests/conftest.py:isolate` sets `LEM_APPS` (the doctor's own seam,
     `cli/doctor/look.py`) to a folder of the test's root that holds a stand-in browser
     program, which writes a small PNG at its `--screenshot=` path, so that no case starts the
     developer's own browser and every case of `--made` (the unit cases of
     `tests/unit/landing/` that hand a page in, and `tests/journeys/explaining.py`) takes its
     picture from the stand-in; a journey inherits it through the environment. The drafts'
     own PNGs of those cases, and `drafted`'s read of `result["picture"]`, go.
   - The case that proves it, for criterion 2 only (a break there is silent and reaches the
     topic): one table test of the browser's call with stand-in programs, a row each for an
     exit with a picture, an exit with an error that leaves a helper in its group, and no end
     before the limit (a limit of a few seconds against a stand-in that sleeps far longer):
     the program got `--headless=new`, `--use-mock-keychain` and a `--user-data-dir` inside
     the throwaway folder, no process of its group is left, and the profile folder is gone.
     Criterion 1: no test: loud: a page with no picture stops the proposal
     (`explainer_row.unready`, "has no picture that reads"), and every case of `--made` above
     runs through the new path. Criterion 3: a break of the give-up's record is silent and
     reaches the topic "A task's record is lost or wrong: its state" (a first picture failure
     printed but not written by `explainer_files.written` lets `again` find no give-up, and the
     second never blocks). So one unit case of `explainer_end.ended` with a failing stand-in
     browser, twice for one tip and round: the first leaves the page due, the second holds the
     task blocked with the cause. The tester first breaks that write in a throwaway copy, as
     its rule 2 says: when a case on the base fails there, no new case, and the criterion
     names that case.
2. **The standing texts and the item.** The writer. The places of rules 1 to 3 above that
   are task 2's, and the documents the change makes false:
   - `skills/lem/prompts/landing-explainer.md`: the brief gives two paths, the page and its
     Markdown version; the step where the builder writes the page carries rule 3 (its first
     screen is the public picture: no secret, no absolute path); step 3 (the builder takes the
     picture) goes, and with it step 2's "with the picture of step 3", step 4's "or its picture
     cannot be made", "A page after a repair"'s "Take a new picture (step 3)", and "The early
     page"'s "Take no picture of the page (step 3)".
   - `skills/lem/stages/land.md`, step 6: the builder writes the page and its Markdown
     version; Lem takes the picture when the session runs `--made`; a `--made` whose picture
     fails is a give-up Lem writes, which the session says in one line: the first leaves the
     page due, so the session starts the builder once more; the second holds the task blocked
     with its reason, and the session waits.
   - `agents/lem-builder.md`, the line on the writes of the explainer page, when it names the
     picture.
   - `skills/lem/harness/claude-code/take-screenshot.md`: the explainer page's picture is Lem's
     own (`lem land explainer --made`); `take-screenshot` stays for a picture of the product.
   - The docs pages of `docs/` that say the builder takes the page's picture, or that name the
     row `browser` of `lem doctor` for it, found with `grep -rn -i "picture\|browser" docs/*.md`.
   - Remove the backlog item
     `docs/backlog/the-explainer-page-s-builder-on-a-seat-runs-in-a-sandbox-where-no-browser-starts.md`,
     which this task holds.
   - File one backlog item for the neighbor this task leaves (below): a builder on a seat
     cannot take a picture of the product, since the sandbox of `lem seat run` refuses a local
     port and Chromium's Mach port (PR 432, decision 4).

## Decisions

- **Lem takes the picture; no builder needs a browser for the page.** The ask asked for the
  page job to start where a browser can start, at its source, in one place. Three ways were
  priced:
  - *Start the page's builder on the Agent tool* (what three sessions did by hand: PR 424
    decision 4, PR 432, PR 434): one sentence of `harness/claude-code.md`, but it reaches only
    sessions in Claude Code; a Codex session starts every worker with `lem seat run`
    (`harness/codex.md`, "spawn-builder"), and it drops the seat the developer chose for the
    page's builder.
  - *Open the sandbox of `lem seat run` for a browser*: it widens the reach of every builder of
    a seat, which the topic "A builder or a lead works outside its brief" guards, to save one
    picture.
  - *Lem takes the picture at `--made`* (chosen): the picture is of a page Lem keeps, at a
    fixed size, so it is Lem's own act; the command runs in the session, outside every worker's
    sandbox, in both harnesses; and the builder loses one step, the slowest of the job's
    failures. It adds no command, no setting and no tool: the browser is the one the doctor
    already requires for this picture.
- **A failed picture is a give-up of today's path** (first give-up leaves the page due, the
  second blocks the task), written by Lem at `--made` since the picture is Lem's act, so the
  landing's steps and records do not change form.
- **The tests' browser is a stand-in under `LEM_APPS`**, the doctor's existing seam: with the
  test's empty home, the finder would find no Playwright cache, and on a Mac with Google
  Chrome it would start the developer's own browser in every case of `--made`.

## The bar

- tests/unit/landing/test_page_stands.py: 1 test removed,
  `test_the_page_of_the_tip_proposed_before_stands_through_a_clean_rebase`, whose one check
  (`page_stands.stands(facts()) == OLD`) moved as the row `a clean rebase` of the table of
  `tests/unit/landing/test_page_stands_rebase.py`, the same rule's other rows; no check is lost.
  The suite was at its budget of 1,181 functions, and the test of criteria 2 and 3 takes one.

## Not verified

- The time a picture takes inside `--made` on other machines: one call on 2026-12-08 took 1.5 s
  (`take-screenshot.md`); the time limit is a guess, set well above it.
- A page whose drawing needs time after its load: the builder's page is a file with no event
  stream, which the call of `take-screenshot.md` takes.
- One page builder per commit on a real task, on Lem's default seat and on a seat from the
  settings (criterion 1): both seats get the same brief (`explainer_round.told` and
  `explainer_told.round_builder` read no seat), but only a real landing on the release that
  carries this change shows the count in the task's events. A stage file's test is a real task
  (AGENTS.md, "Checks").

## Out of scope

- A picture of the product by a builder on a seat (PR 432's overlay): the sandbox refuses a local
  port as well as the browser; task 2 files it as a backlog item.
- Astra's trial of one page author after the review (the talk of 2026-12-18, Q10).
- Lem's own lines on the page (a decision's reason) that hold an absolute path: the builder
  places them today and after the change alike.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.3 Astra at high (its pane's status line; the seat
`codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`, not a stand-in), and the defender,
Claude Code, Opus 5.5 at high (its pane's status line). Different families. Six turns, in
`talk-turns.md` of the task directory.

The say-back agreed with the criteria and the code: no question 1.

2. Settled: a picture that fails at `--made` is a give-up that Lem writes, counted by
   `explainer_end.again` and `blocked`; `land.md` step 6 says the session's action (rule 2,
   tasks 1 and 2). Closed at the cause. Settled by the two, not checked by the review.
3. Settled: the browser starts as a group leader (`kernel/procs.py:start_group`), and in every
   end the whole group is stopped and waited for before the profile goes; the table test checks
   the flags. Closed as a layer over decision 1, whose cite is criterion 2. Settled by the two,
   not checked by the review.
4. Settled: rule 3 keeps the public first screen in the builder's text (task 2). Closed at the
   cause. Settled by the two, not checked by the review.
5. Settled: `pinned` loses its picture refusal; `explainer_end.recorded` asks for the picture,
   `explainer_page.ended` (Lem 0.4.26) does not. Closed at the cause. Settled by the two, not
   checked by the review.
6. Design choice. The reviewer: rule 2's places miss three messages that still name the builder
   for a picture Lem took: `explainer_told.after` ("the builder gave the page up"),
   `explainer_block.block_of` ("no builder made the explainer page of TIP") and
   `propose_picture.refusal` ("when the builder said that ... a browser is missing"). The
   defender: no refutation; rule 2's search spelled no "gave ... up"; a second repair is not
   allowed in the talk. Plan stage step 5 took it: the gate judged it checkable against
   criterion 3, whose "says what went wrong: the cause" the three messages break; the pick is
   the reversed position, the three places in rule 2 and task 1.
7. Settled: `tests/conftest.py:isolate` sets `LEM_APPS` to a stand-in browser. Closed as a layer
   over decision 3, whose cite is existing code (`cli/doctor/look.py`, `LEM_APPS`;
   `cli/doctor/browser.py:programs`). Settled by the two, not checked by the review.
8. Design choice. The reviewer: no observed result shows one builder on a real task on both
   seat paths, and no existing case runs the give-up sequence through go on end to end
   (`tests/unit/landing/test_hold_old_reader.py` calls `blocked` directly;
   `tests/unit/landing/test_owner_step_hold.py:stepped` clears another hold;
   `tests/histories/story.py:explainer` sets the made round directly), so a first picture
   failure that skipped `explainer_files.written` would pass them all. The defender: both seats
   get the same brief by construction (`explainer_round.told`, `explainer_told.round_builder`
   read no seat, which the reviewer agreed); the sequence through go on is today's code
   (`again`, `blocked`, `explainer_block.spent`); a stage file's test is a real task
   (AGENTS.md, Checks). Plan stage step 5 took it: the gate judged it checkable against the
   rule of a test only for a break worth catching (AGENTS.md, "Checks"; `agents/lem-tester.md`,
   rule 2): the skipped write is silent and reaches the topic "A task's record is lost or
   wrong: its state", so criterion 3 gets one unit case of `explainer_end.ended` under the
   tester's break-first rule; the builder count of criterion 1 is a stage file's behavior, so
   it gets a line under "Not verified".

Mechanisms the repairs added: the whole-group stop of the browser in every end (question 3),
a layer over decision 1, cite criterion 2; the stand-in browser under `LEM_APPS` (question 7),
a layer over decision 3, cite existing code.

Raised, not argued: a SIGTERM of Lem during the capture can leave the browser in its own
session (`kernel/procs.py:start_group`, compare `app/landing/rebuild_run.py:ended`); task 1.

No addition was refused as unpriced.

What changed in the plan (commit e69b837df): a new part "Rules and their places" with three
rules (question 6); task 1: `made` takes a word from its caller (question 5), `pinned` loses its
refusal (question 5), a picture failure is a give-up Lem writes (question 2), the group stop in
every end (question 3), no picture path in the builder's brief and command (question 6),
`explainer_row.holds` and the CLI's texts (question 6), the stand-in browser for the existing
cases (question 7), a new test for criterion 2 only (questions 3 and 8); task 2: rule 3's place
(question 4), the session's action at a picture's give-up in `land.md` step 6 (question 2), the
prompt's places (question 6); Decisions: decision 2 reworded, decision 3 added (questions 2 and
7); Out of scope: Lem's own lines with a path (question 4).
