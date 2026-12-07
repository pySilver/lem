# A red check of Lem is a defect again: the act's line and the hook-cost bound

careful: yes, because "A pull request says green when it should not: ... the bar went lower" is reached by task 2, which deletes the hook-cost timing case, and "The correction hook ... slows every message he types" is the thing that case guarded.

## Acceptance criteria

Size: full, because two separate causes are fixed (the board's act line and the hook-cost bound) and a ruling is added.

1. Each line that an action writes on the board, what came of it or the failure line, stays through every later redraw of that part of the page, in the task panel's head and in the rows of "Waits for you", until the next action at the same place replaces it, the row or the panel it stands in leaves the page, or the owner leaves the page.
   1. The owner clicks "Open the session" on the panel of task gift-note, at 430x932 in the light theme.
   2. The board writes "Switched to the task's session." in the panel's head.
   3. A few milliseconds later the board's stream redraws the panel.
   4. The line is still there.
   5. A later push redraws the panel again, and the line is still there.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_act_note.py` in `tests/browser/test_act_note.py`
2. When an action on the board fails, its line "It did not go:" with the reason, marked as a failure, stays in the panel's head after the stream redraws the panel, so the owner can read why it failed.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_act_note.py` in `tests/browser/test_act_note.py`
3. The hook-cost timing case is deleted from `tests/hooks/test_cost.py`, and a comment at its place says why: on a busy machine no fixed limit tells a hook that is 40 ms slower from an unchanged one; the case that each hook imports only its allowed modules stays, and no case of the change gains a retry, a rerun mark, a sleep or a skip.
   - no test: the change deletes a case; a test laid over the base commit would only find the base's case there, and the deletion with its comment is in the diff
4. `docs/rulings/rulings.md` holds, under "The plan, the build and the tests", the owner's ruling of 2026-12-07 that a check of Lem's repository that fails is never run again in order to pass: its cause is found and fixed, or the case is deleted with the reason written where it was; a run that only reproduces the failure, or follows a repair of the machine that the failure names, is no such rerun.
   - no test: the criterion is a sentence of `docs/rulings/rulings.md`

## How it works

The line of an act lives from its click to one of three ends. A redraw is none of them.

```mermaid
stateDiagram-v2
  state "No line" as N
  state "The line shows after the button" as L
  N --> L: "the owner clicks, the server answers or fails"
  L --> L: "the stream redraws the panel or the row"
  L --> L: "the next click at the same button writes its own line"
  L --> N: "the row or the panel leaves the page"
  L --> N: "the owner leaves or reloads the page"
```

## Tasks

1. **The act's line survives every redraw of its part.** Serves criteria 1 and 2.
   `tools/board-kit/controllers/agterm.js:note` puts the line in as an element of the browser's
   own, which every morph of the panel's head or of a row of Waits for you takes away
   (`investigation.md`). Keep it through a refresh's morph of the page and a push's morph of a
   part, at each of the three places that carry the act (`data-action="agterm#go"`): the button
   of the panel's head (`src/lem/board/templates/task/head.html`, `p.go` of `parts.html`), a
   row's `a.wr-verb` for a viewer at the Mac, and a row's `.wr-acts` button for a viewer through
   the tailnet door (`src/lem/board/templates/waits.html`, `wait_row`).
   The line must also hold two redraws that are no morph. A tab of the panel (Criteria, Checks)
   loads the task's frame again (`task/panel.html`, `data-turbo-frame="task"`), and Turbo's
   `FrameRenderer` empties the frame and keeps a permanent element only when the new content
   holds an element of its id (`getPermanentElementMapForSnapshot`), which the server never
   renders: the line of gift-note's head stays through a tab change of gift-note, since its
   button and its panel are still in the page. And Back shows the page from Turbo's snapshot,
   which holds every element of the browser's own: after a visit to another view the owner left
   the page, and the line must not come back with it. A handler on `turbo:before-cache` alone
   does not tell the two apart: a tab is a frame visit with `data-turbo-action="advance"`, whose
   `proposeVisitIfNavigatedWithAction` caches a clone of the page taken before the frame renders,
   and that cache sends `turbo:before-cache` too (`viewWillCacheSnapshot`). So the line's end
   tells the two visits apart (the ladder's decision 11): it stays in the live page through a
   frame visit of the same task, it is taken out of the clone that any visit caches (the
   snapshot itself, not only the live page), and it leaves the live page only at a visit that
   leaves the task's panel. `controllers/stream.js`, `search.js` and `pictures.js` clean their
   own state for the snapshot on `turbo:before-cache`, and the copy mark's case of
   `tests/browser/test_copy_mark.py` holds the same end at Back. The board has a precedent for the
   morph's fault: `tools/board-kit/loading.js` makes its sign a permanent element with an id the
   server never renders, which holds a morph and not a tab change. Read Turbo's own morph and
   frame code before choosing (`npm --prefix tools/board-kit ci` installs it under
   `tools/board-kit/node_modules/@hotwired/turbo`; the bundle
   `skills/lem/assets/vendor/board-app.js` holds the same code, built): check that a line of
   gift-note's panel does not stay when the frame brings another task's panel (an end of
   criterion 1), and that two buttons of one page never share an id. No wait, sleep or retry in
   the code or in a test. Rebuild `skills/lem/assets/vendor/board-app.js` with
   `npm --prefix tools/board-kit run build -- --keep-icons`.
   Tests, in `tests/browser/test_act_note.py`, beside the reproducing case of 2402d5db1: the line
   stays after a refresh and after a later push of the task's frame; a failed act's line, with
   its class `bad`, stays after a refresh; a row's line in Waits for you stays after a push that
   morphs that row; a failed act's line of a row's `.wr-acts` button, the board seen through the
   tailnet door, stays after a push that morphs that row; the line stays after a tab change of
   the same task's panel, also through the tailnet door when the server no longer draws its
   button; the line is gone when another task's panel comes, when its row leaves, after Backlog
   and then Back, and after another task's panel and then Back.
   Then the browser cases of `tests/browser/test_kept.py` (all widths and themes, the 430x932
   light one among them), `tests/browser/test_keys.py` and `tests/browser/test_act_note.py`.
   Files: `tools/board-kit/controllers/agterm.js`, `skills/lem/assets/vendor/board-app.js`,
   `tests/browser/test_act_note.py`, and the comment of `tools/board-kit/README.md` that says what
   a morph keeps when it is made false.
2. **The hook-cost timing case is deleted, with its reason.** Serves criterion 3. The owner's
   choice A on breaker 20 (decision 21): on this Mac at a load of 7.7 to 27.5 on 10 cores, an
   unchanged hook's gap over a bare start (79.6 ms, `corrections`) was over the gap of a hook with
   40 ms more work (62.1 ms, `stop`), so no fixed limit tells them apart (the task directory's
   `reports/02-hook-cost.md`). In `tests/hooks/test_cost.py`, delete
   `test_a_selector_takes_at_most_55_ms_at_p95` and what only it uses (`BUDGET`, `RUNS`, `QUIET`,
   `SLOW`, `MEASURES`, `bare`, `clocked`, `p95`, `measured`, `busy`, `over_budget`, and imports
   left unused), and write a comment at its place that says why it was deleted, with those
   measures and their source. The module's docstring says what the file holds now. The cases of
   the imports stay as they are. Files: `tests/hooks/test_cost.py`.
3. **The ruling, and the documents the change makes false.** Serves criterion 4. Add the
   owner's ruling of 2026-12-07 as one bullet under "The plan, the build and the tests" of
   `docs/rulings/rulings.md`, in the form AGENTS.md gives a ruling (a bold sentence, at most three
   lines more, his day at the end), with the two runs that are no rerun. `tests/unit/guides/test_rulings.py`
   must stay green. Then search the docs, the stage files and AGENTS.md for a text that tells an
   agent to run a failed check again, or that names the 55 ms bound or the busy skip as the
   current rule, and correct each; a finished plan of `docs/plans/` keeps its words.
   Files: `docs/rulings/rulings.md`, and each document the search finds.

## Plan talk

Who argued the plan:

- Reviewer: Codex, `gpt-6.2-sol` at `high` (its pane's status line: "GPT 6.2 Sol high"), the
  seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`. It sat alone; no stand-in.
- Defender: Claude Code, Opus 5.5 at `high` (its pane's status line: "Opus 5.5 high").

Five turns: the request, the reviewer's list of four, the repairs of all four, the reviewer's
answers, and the close. The turns are in the task directory's `talk-turns.md`.

The list, as the reviewer numbered it:

1. **What evidence can satisfy the stop rule of the hook bound** (task 2). Repaired in
   8a50bb53c: each claim of the bound names the measure that holds it (this Mac measured; the
   runner's unchanged hook only from the pairs the old logs print, of `started`; the new events
   and the hook with 40 ms more on the runner an unmeasured estimate); each case prints both
   p95 values on a pass; the stop rule's guessed 5 ms became the largest rise of a bare p95
   over its best among the measures used. It then held, layer over the fixed p95-gap bound of
   criterion 3: the rule checks the window's width and reserves no margin at the chosen bound
   (unchanged at most 45 ms, slow at least 65 ms, an allowance of 12 ms: a bound of 60 ms lets a
   slow hook that lost 12 ms to the bare tail pass at 53 ms). No refutation. **A design
   choice**: the plan's rule (the window wider than the allowance, any bound in it) against a
   rule that also places the bound with the allowance on each side. The ladder's decision 13,
   by the gate (checkable on the criteria of the bound then): the bound sits one allowance from
   each edge, and the window must be wider than two allowances. Written into task 2, then
   replaced there by decision 21, which deletes the timing case.
2. **Which event task 2 times for each selector.** Repaired in 8372df90a: `corrections` on a
   typed message with `collect = true`, a session of its own each run and the stand-in worker;
   `load-fence` on a Bash test run of a repository that names the test; the rest on `started`.
   It then held, at the cause: `precompact` still gets `started`, and
   `src/lem/hooks/precompact.py:answer` returns before `phase_in` on any event but PreCompact
   (`tests/hooks/test_precompact.py:test_precompact_gives_the_handoffs_headings_with_the_phase`
   has the real event). No refutation. **A design choice**: the plan's events against the same
   with `precompact` on a PreCompact event of a task with its session brief. The ladder's
   decision 12, by the gate (checkable on the criteria of the bound then): `precompact` runs on
   a PreCompact event. Written into task 2, then replaced there by decision 21, which deletes
   the timing case.
3. **What keeps or ends the line at a tab change and at Back** (task 1). Repaired in
   9e94ac0fb: a tab change of the same task keeps the line; Back does not bring it again, the
   line taken out on `turbo:before-cache`. It then held, layer over the line's lifetime of
   criterion 1: a tab is a frame visit with `data-turbo-action="advance"` (`parts.html:frame_attrs`),
   whose `proposeVisitIfNavigatedWithAction` caches a clone of the page taken before the frame
   renders, and `cacheSnapshot` sends `turbo:before-cache` (`viewWillCacheSnapshot` in the
   bundle): a handler there clears the line the tab change kept, and the cached clone still
   holds it for Back. No refutation. **A design choice**: the plan's `turbo:before-cache`
   against an end of the line that tells a tab's frame visit from a visit to another view, and
   keeps the line out of the clone a frame visit caches. The ladder's decision 11, by the gate
   (checkable on criterion 1 and task 1's tests): the line's end tells the two visits apart.
   Written into task 1.
4. **Does task 1 cover the act through the tailnet door.** Repaired in e2877ecdc: task 1 names
   the three places that carry `agterm#go` (the head's `p.go` button, a row's `a.wr-verb`, a
   row's `.wr-acts` button) and tests a failed line of the `.wr-acts` button through a row's
   morph. Closed: settled, `src/lem/board/templates/waits.html:wait_row` and
   `task/head.html`; settled by the two, not checked by the review.

Mechanisms a repair added:

- Each hook-cost case prints its two p95 values and their difference on a pass (question 1),
  so that a passing Shadow CI run is a runner measure. It sat on the criterion of the bound then
  ("beside the bound are the measures it came from, at least one ... from a Shadow CI runner").
  The reviewer's word: a layer over the fixed p95-gap bound, which it holds. Decision 21
  deleted the timing case, and this print with it.
- The line taken out on `turbo:before-cache` (question 3). It sits on the line's lifetime of
  criterion 1. The reviewer's word: a layer over that lifetime, and it holds. The ladder's
  decision 11 replaced it: the line's end tells a frame visit of the same task from a visit
  that leaves the panel, and keeps the line out of every cached clone.

Raised after the first turn, not argued: none. Refused as unpriced: none.

What changed in the plan, by question and by task:

- Task 1: the three places of the act (question 4); a tab change and Back, the Turbo source
  path, and two tests (question 3).
- Task 2: the event of each selector (question 2); the measure behind each claim, the print on
  a pass and the stop rule (question 1). Decision 21 then replaced the whole bound with the
  deletion of the timing case.
- Decisions of the plan: the lifetime's ends (question 3); a row's failure line (question 4).
- What it will not verify: the runner's estimates and the load in the bare tail (question 1).

## Decisions of the plan

- **The line's lifetime is that of its button in the page.** The plan takes "the next action at
  the same place" to be the next click on the same button, and "the owner leaves the page" to be
  a load of another page or a reload, which already drop every element of the browser's own,
  and a visit to another view (Backlog, Done) that Back then undoes, whose snapshot must not
  hold the line. A tab change of the same task's panel is a redraw of that part, not a leave:
  the button and the panel stay. It rests on criterion 1's text and on decision 9 (the
  experts' end: a row or panel that leaves takes its line).
- **No check bounds the time of a hook any more.** The owner's choice A on breaker 20
  (decision 21). `test_a_selector_imports_only_its_allowed_list` still fails a new import on
  any machine at any load, the usual way a hook gets slower; a hook that gets slower with no new
  import is not caught.
- **A failure line in a row of Waits for you is held by criterion 1** ("the failure line" in
  "the rows of Waits for you"); task 1 tests a row's line at the Mac and a row's failed line
  through the tailnet door, and the failure's class is the same code path as the panel's, which
  criterion 2's test holds.
- **Where the reason of a deleted case goes**: in the file the case was deleted from, as a
  comment at its place, with the commit that deletes it naming it too. Criterion 4 says "written
  where it was"; the ruling's bullet says this in its words. Task 2 deletes the timing case so.
- **The watch of the maintaining session is not edited here.** Decision 4: it is a session-only
  prompt, in no file of this branch. The pull request says so.

## What it will not verify

- That no other case of Lem fails at random: this task fixes the two the 14 runs showed.

## The bar

- `tests/hooks/test_cost.py`: the timing case of the hooks is deleted, so no check bounds a hook's time; on a busy machine no fixed limit told a hook 40 ms slower from an unchanged one (decision 21, the owner's choice on breaker 20).
