# A builder is told of other open tasks on its files

careful: yes, because the builder's standing rules and its brief change, and the topic "A builder or a lead works outside its brief" is in reach: a brief that names another task's branch and files must not lead a builder into that task's worktree or branch.

The request: `docs/backlog/a-builder-is-not-told-of-other-open-tasks-on-its-files.md`, option (a),
the owner's pick of 2026-11-29, with his two cases of that day: four open tasks change the board,
and six tasks of 2026-11-27 and 11-28 each filed their own item for one defect.

## Acceptance criteria

Size: full, because the change adds a command, widens the check before an item is filed, and changes the builders' standing rules and three stage texts.

1. When the lead writes a builder's brief, the brief names each other open task of Lem in this repository whose branch changes a file that the plan names for that builder's task, with the other task's slug, its stage and the files in common, and the task's pull request names the same tasks; a branch that is no Lem task is never named.
   1. Task `gift-note` is building, and its branch changes `shop/export.py`.
   2. The plan of task `export-dates` names `shop/export.py` and `shop/report.py` for its task 1.
   3. The lead writes the brief of task 1's builder.
   4. The brief says: another open task changes your files: `gift-note` (building): `shop/export.py`.
   5. The pull request of `export-dates` names `gift-note` and `shop/export.py` too.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_overlaps.py` in `tests/unit/task/test_overlaps.py`, `tests/fakes/git.py`, `tests/unit/task/spaces.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_task_overlaps.py` in `tests/contract/test_task_overlaps.py`, `tests/fakes/command.py`, `tests/fakes/repo.py`, `tests/unit/task/spaces.py`
2. A task that ended, a task with no branch yet, and a task whose branch shares no file with the builder's task are not named; when no task is named, the brief says nothing of other tasks.
   1. Task `gift-note` landed yesterday, and task `invoice-logo` is building on `shop/invoice.py` only.
   2. Task `report-totals` is queued and has no branch.
   3. The brief of `export-dates` task 1 (`shop/export.py`, `shop/report.py`) names none of them, and has no line about other tasks.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_overlaps.py` in `tests/unit/task/test_overlaps.py`, `tests/fakes/git.py`, `tests/unit/task/spaces.py`
3. When Lem cannot read another open task's branch or its base, the brief names that task with the reason, so that the builder knows its facts are not complete: task `gift-note`, whose branch is not on this machine, is named as "`gift-note` (building): not read, its branch is not here".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/task/test_overlaps.py` in `tests/unit/task/test_overlaps.py`, `tests/fakes/git.py`, `tests/unit/task/spaces.py`
4. The fast track's builder runs Lem's check for the other open tasks twice: before its first edit, on the files it expects to change, and before its report, on the files it changed; its report names each task the checks found, and says nothing of other tasks when they found none.
   1. Task `gift-note` is building, and its branch changes `shop/export.py`.
   2. The fast track's builder of `export-header` expects to change `shop/report.py` only, and the first check finds no task.
   3. Its change ends up in `shop/export.py` too, and the second check finds `gift-note`.
   4. Its report names `gift-note` and `shop/export.py`.
   - no test: the fast track's two checks are sentences of `skills/lem/prompts/small.md`; the command they run is held by criterion 1's tests.
5. A builder that is told of another task keeps to its own brief: it reads and edits no file of that task's worktree or branch, and changes no file its brief does not name to keep clear of it; where its change and the other task's change meet in one file, its report says where, and the pull request says it too.
   - no test: rule 1 and rule 9 of `agents/lem-builder.md` and step 6 of `skills/lem/stages/land.md` are sentences; the lines the builder compares are held by criterion 1's tests.
6. Before an agent files a backlog item, the items that other open tasks' branches add count as open items, with the task that adds each, and the pull request names the other task's item it relied on; with no other task open, nothing changes.
   1. Task `red-check` is building, and its branch adds `docs/backlog/the-red-check-reads-a-folder-as-missing.md`.
   2. The builder of task `serve-restart` meets the same defect and runs the check before it files an item.
   3. The check names the item of `red-check`'s branch, with `red-check` beside it.
   4. The builder names that item in its report and files no second item.
   5. The pull request of `serve-restart` names that item and `red-check`.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_other_branches_items.py` in `tests/unit/landing/test_other_branches_items.py`, `tests/fakes/git.py`, `tests/unit/landing/proposals.py`, `tests/unit/landing/worlds.py`, `tests/unit/task/spaces.py`
7. When a task is dropped, Lem names each backlog item its branch adds that never landed, so that the owner can keep it: task `red-check` is dropped, and Lem says that its branch adds `docs/backlog/the-red-check-reads-a-folder-as-missing.md`, which the base does not have.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_clean_items.py` in `tests/unit/landing/test_clean_items.py`, `tests/fakes/git.py`, `tests/unit/landing/worlds.py`, `tests/unit/task/spaces.py`

## How it works

The lead writes a builder's brief, and Lem's check reads each other open task of this repository:

```mermaid
flowchart TD
  A["The lead writes a builder's brief"] --> B["Lem reads each other open task with a branch"]
  B --> F{"Lem can read its branch and its base?"}
  F -->|"no"| G["The brief names the task with the reason"]
  F -->|"yes"| C{"Its branch changes a file of the builder's task?"}
  C -->|"yes"| D["The brief names the task, its stage and the files in common"]
  C -->|"no"| E["The brief says nothing of it"]
  D --> H["The builder keeps to its brief and says where the changes meet"]
  H --> I["The pull request names the task and where the changes meet"]
```

## Tasks

1. **The command `lem task overlaps SLUG PATH...`.** Serves criteria 1, 2 and 3. A read-only use
   case in `src/lem/app/tasks/overlaps.py` and its leaf `src/lem/cli/task/overlaps.py`, registered
   in `src/lem/cli/task/verbs.py`, with `tests/unit/cli/tree.json` updated. For each task of
   `task_reads.surveyed` whose status is not in `claim.ENDED`, that is not `SLUG` and that has a
   `branch`: its tip (the local branch by its full ref, `git.tip` of `refs/heads/BRANCH`, never a
   bare name that a tag can answer, else origin's as last fetched with `git.remote_head`), its
   base, the merge base of the two, and `changed_paths` from the merge base to the tip. The base
   is origin's as last fetched (`git.remote_head` of the base's name), as the landing's world
   reads it (`src/lem/app/landing/world.py`, `origin`) and as the task's branch was cut from it
   (`src/lem/app/tasks/worktree.py`, `start_of`), never the local base branch, which can lag and
   put the base's own files into the diff. The base's name comes with no fetch and no refusal:
   the rule of `ended_rules` in `src/lem/app/landing/cleanup_world.py` (the recorded one, else a
   part's feature branch as the feature's record names it, else the settings'), moved into
   `src/lem/app/tasks/bases.py` as one function that both call; `bases.chosen`, whose
   `on_origin` fetches for a part, is not called. A part with no base by name, and a base that
   origin does not have here, are a base that does not read. The result lists each task whose changed
   paths meet the PATHs (a PATH that ends in `/` meets every path under it): its `slug`, its
   `status`, its `branch` and its `files` in common, each file with the `lines` the other branch
   changes in it, as ranges of the file at the merge base (the hunks of a diff with no context
   from the merge base to the tip, each range with the name of its enclosing function from the
   hunk header, `@@ ... @@ NAME`, which lines added above it on the base do not move; a new
   method of the git changes port,
   `src/lem/ports/git_changes.py`, with its adapter and its fake). The lines are the fact that
   lets the builder say where the two changes meet without a read of the other branch
   (criterion 5). A task whose tip, base or merge base does
   not read is listed with `files: []` and a `why`, never left out (criterion 3). Only the tasks
   of Lem's state folder are read, so a branch that is no Lem task is never named. The paths of
   one task's branch against its base are one function of the app, which tasks 2 and 3 call too.
   It writes nothing: it does not call `where.worktree`, which makes the worktrees' folder. Unit
   cases on `tests/fakes/git.py` (`ModelGit`) for each rule of criteria 1 to 3, and one contract
   or journey case in a throwaway repository with two tasks' branches, whose local base branch
   lags origin's. Files:
   `src/lem/app/tasks/overlaps.py`, `src/lem/cli/task/overlaps.py`, `src/lem/cli/task/verbs.py`,
   `src/lem/app/tasks/bases.py`, `src/lem/app/landing/cleanup_world.py`,
   `src/lem/ports/git_changes.py`, `src/lem/adapters/git_cli_changes.py`, `tests/fakes/git.py`,
   `tests/unit/cli/tree.json`, new test files under `tests/unit/task/` and `tests/journeys/` or
   `tests/contract/`.
2. **The items that other open tasks' branches add count as open items.** Serves criterion 6.
   - `lem land alike` (`src/lem/app/landing/alike.py`, `asked_of`): beside the items at the
     task's own tip (`backlog.at_tip`), the items each other open task's branch adds to the
     backlog folder (at its tip, not at its merge base: the rule of `filed_of` in
     `src/lem/board/views/branch.py`), read with task 1's function. Jev scores them with the
     others, and each such item in `alike` and in `read` carries the slug of the task that adds it
     (a new key `task`, absent for an item of the own tip) and its whole text as that branch's tip
     holds it (a new key `text`, absent for an item of the own tip), so that the agent reads the
     item it judges from Lem's output and never from the other task's branch or worktree
     (criterion 5). The `jev-same` refusal of `lem land file` carries, for each item of another
     branch it names, that item's task and whole text, so that no second Jev call is needed
     (decision 3, the ladder's pick on talk question 2). An item is the
     task that adds it and its path: an item of another branch is never folded into an item of
     the own tip or of a third branch at the same path, since two tasks name two defects of one
     title by the same file (`src/lem/model/landing/item_names.py`, `names_for`, looks only at
     its own tip). Where a path is a key inside the app (Jev's candidate, its scores in
     `judge_same.scores_of`, `alike.named`), an item of another branch is keyed `SLUG:PATH`;
     what the agent reads shows `path` and `task` apart.
   - `lem land file` (`src/lem/app/landing/filing.py`, `act`), which files a review's defects
     outside the change: its shelf, the items Jev is asked about before it writes (`judge_same.checked`),
     takes the items other open tasks' branches add too, from the same function as `alike`, and
     `--same rN.M=SLUG:PATH` names such an item by its task and its path
     (`src/lem/model/landing/filing_flags.py`, `same_of`), while `--same rN.M=PATH` keeps naming
     an item of the own tip. Its `jev-same` refusal names each such item as `SLUG:PATH`. A
     finding so held is recorded as `Filed`, disposition `same`, its `path`, and a new key `task`
     beside it, absent for an item of the own tip (`src/lem/records/landing/review.py`; a new
     optional key, which the release before still reads, since a record struct does not refuse
     an unknown key, `src/lem/records/base.py`; its test reads a `Filed` of the old form). At
     `propose`, such an item is not `item-gone` while the branch of its own `task` still adds its
     path (`src/lem/model/landing/propose_filed.py`, `lost`), never another task's item at the
     same path (decision 5, the ladder's pick on talk question 3); when that task ended without it, the
     refusal is `item-gone` as for any lost item, and `lem land file SLUG --again` files it on
     this branch. With Jev off, `judge_same.checked` asks nothing, so the review must see those
     items itself: the review's facts (`src/lem/app/landing/review_facts.py`, `gathered`) list the
     items other open branches add, each with its task, beside the base's items, so that a review
     names such an item as a defect's `open` item. The pull request's line for a finding held by
     such an item names the task that adds it (`src/lem/app/landing/pr_outside.py`), as criterion
     6's case says (decision 4, the ladder's pick on talk question 1).
   - `lem land propose`: a line of the notes that names the path of an item another open task's
     branch adds passes the `no-bar-call` gate as one that names an item of the tip does
     (`src/lem/model/landing/propose.py`, `written`, and `propose_lines.bare`), so that the pull
     request names the item it relied on, with the task that adds it. Those paths are a fact of
     their own, `elsewhere` beside `in_tip` in `src/lem/app/landing/propose_seen.py`, read at the
     proposal: `bare` and `propose_filed.lost` read `in_tip` and `elsewhere`, and `in_tip` keeps
     its meaning, the tip's items, for every other reader (`propose_gates.own_item`). A source
     task that landed before the proposal is no hole: `base.holds` comes before `propose.holds`
     (`src/lem/model/landing/phases.py`, `PREPARING`) on a world read after a fetch
     (`src/lem/app/landing/step.py`), so `base` brings its item into the tip first. A source
     task dropped before it leaves the line with no item, and the refusal is right: the finding
     gets a bar call or an item of this branch.
   Unit cases for an item of another branch named by `alike`, an item of an ended task left out,
   one path on the own tip and on another branch with two texts (two items, each with its own
   score), one path on two other branches (two items), a notes line that names another task's item passing the gate, a review's
   defect that `file` holds with `--same` on another task's item, and that item's task ended
   (`item-gone`).
   Files: `src/lem/app/landing/alike.py`, `src/lem/model/landing/alike.py` when the key goes
   there, `src/lem/app/landing/propose_seen.py`, `src/lem/app/landing/filing.py`,
   `src/lem/model/landing/filing_flags.py`, `src/lem/model/landing/propose_filed.py`,
   `src/lem/app/landing/review_facts.py`, `src/lem/app/landing/pr_outside.py`,
   `src/lem/records/landing/review.py`, the tests of
   each under `tests/unit/landing/`. The unit cases add a review's facts with another branch's
   item and its task, and a pull request's `same` line that names the task.
3. **The clean of a dropped task names the items its branch adds that never landed.** Serves
   criterion 7. `lem land clean` (`src/lem/app/landing/clean.py`), which every dropped task takes
   (the drop of `skills/lem/stages/correct.md`, and step 3 of a wake for a dropped task in
   `skills/lem/prompts/session.md`), lists in its result each item of the backlog folder that the
   task's branch adds (absent at the merge base, present at the tip: task 1's function) and whose
   text origin's base does not hold at that path at its tip as last fetched, `world.base` of the
   cleanup's own world (`src/lem/app/landing/cleanup_world.py`, `ended_cleanup`), never the merge
   base: an item that another task landed meanwhile with the same text, by a squash too, is held
   by the base and not listed, and an item whose path the base holds with another text (another
   defect of the same title) is listed. It is read before the branch is deleted, from that world,
   with no call of `bases.chosen`, so a part whose feature ref is gone still cleans up. With no
   base there (`world.base` empty) no merge base defines what the branch adds, so the clean names
   no item and says that the base could not be read and that the branch keeps its commits
   (decision 8, the ladder's pick on talk question 6). Its `say` names them with the way to
   keep one (the branch, which stays when it has commits of its own). The result is output only:
   no key of a record changes. Unit cases for a dropped task with one such item, a landed task (no
   list), a dropped task with none, a dropped task whose item the base got from another task, one
   whose path the base holds with another text, and
   a part with no base. Files:
   `src/lem/app/landing/clean.py`, `src/lem/model/landing/clean.py` when the rule goes there, and
   their tests under `tests/unit/landing/`.
4. **The texts: the brief, the builders' rules, the fast track, the notes and the docs.** Serves
   criteria 1, 4, 5, 6 and 7. After tasks 1 to 3, since the texts name their command lines.
   - `skills/lem/stages/build.md`, step 1: the lead runs `lem --repo WORKTREE task overlaps SLUG
     PATH ...` with the files the plan names for the task, and puts one line in the brief for each
     task it lists, `another open task changes your files: SLUG (STATUS): PATH lines A-B in NAME, ...`,
     or `SLUG (STATUS): not read, WHY`; with none listed the brief has no such line. Beside the line about
     another builder of the same task, which stays. "The report": its "worth a look" part names
     each other open task a brief named, its files in common and where the changes meet, beside
     its three places.
   - `skills/lem/prompts/small.md`: the fast track's builder runs the same command before its
     first edit, on the files it expects to change, and again before its report, on the files it
     changed; its report names each task the checks found, with the part "where my change meets
     another open task's" (file, lines and function), as rule 9 has it, and says nothing of other tasks when
     they found none.
   - `agents/lem-builder.md`: rule 1 says that a task named in the brief is a fact, not a part of
     the work: the builder reads and edits nothing of that task's worktree or branch, changes no
     file its brief does not name to keep clear of it, and says in its report where the changes
     meet (criterion 5, in the rule's own words): it compares the lines the brief gives with the
     lines its own diff changes, by the function names first, since the lines are of the other
     branch's merge base, and names the file, the lines and the function where they meet
     (decision 9, the ladder's pick on talk question 8).
     Rule 9's form of the report gets that part, "where my change meets another open task's",
     left out when the brief named no task; rule 6's first question, "Held by an open
     item?", counts the items that `lem land alike` names from other open tasks' branches.
   - `skills/lem/stages/polish.md` and `skills/lem/prompts/landing.md` (polish item 5): an item
     that `alike` names from another open task's branch is an open item too, a line of "Seen, not
     filed" with its path and that task's slug.
   - `skills/lem/stages/land.md`, step 6: the notes' `## Worth a look` carries the report's lines
     on other open tasks. The fast track's notes carry its builder's under a heading of their own,
     `## Worth a look`, never before the notes' first heading, where `propose` reads each line as
     a should finding that needs a bar call (`src/lem/model/landing/propose_lines.py`, `called`);
     the pull request carries that part as it carries every part of the fast track's notes
     outside its four headings of what was seen (`src/lem/app/landing/pr_notes.py`, `tail`,
     `rest`).
   - `skills/lem/stages/correct.md`, "drop", and `skills/lem/prompts/session.md`, "A wake-up"
     step 4: the line that tells the owner the task ended names each item that `lem land clean`
     listed.
   - `docs/pull-request.md`, "A second look by Jev", and `docs/flow.md`, the sentence on the
     plan's builders: what each now reads, in STE.
   Files: those nine.

## Plan talk

Who argued the plan: the reviewer, Codex `gpt-6.2-sol` at `high` (status line "GPT 6.2 Sol
high"; seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`; another family than the
defender), and the defender, Claude Code Opus 5.5 at `high` (status line "Opus 5.5 high"). Six
turns, nine questions in the reviewer's first list, none raised after it. The talk's turns are
in the task directory, `talk-turns.md`.

The list, as the reviewer numbered it:

1. **Does the rule of criterion 6 reach the items a review files?** `lem land file` read only the
   own tip. Repair 59137a65: its shelf, its Jev check and `--same` take the items of other open
   branches, and `propose_filed.lost` keeps such a path while its task is open. Held: a layer over
   "other open branches' items count as open items" (criterion 6) with two flaws, both checked in
   the code: with Jev off, `judge_same.checked` returns early and the review is given only the
   base's and the own branch's items (`review_facts.gathered`), so `filing_place.named` can write a
   second item; and the pull request's line for a `same` filing names no task (`pr_outside`). A design choice; step 5 logged decision 4 (gate, checkable): B, the review's facts list other branches' items with their task, and the pull request's `same` line names the task.
2. **How does the builder read an item of another branch?** Repair 8d0d8506: `alike` and `read`
   carry the item's `text`. Held: a layer over the branch-access rule (criterion 5); the `jev-same`
   refusal names `lem land alike` without its required `--what FILE` (`cli/land/alike.py`), and a
   second Jev call can leave out the item `file` named. A design choice; step 5 logged decision 3 (gate, cheap): C, the refusal carries each such item's task and text.
3. **What does one path prove about an item?** Repair 8dcb0757, at the cause: an item is its task
   and its path, keyed `SLUG:PATH` inside the app. Held: `--same rN.M=PATH` and `Filed.path` still
   carry the path alone, so two items at one path cannot be told apart, and one task's item keeps
   the path in `elsewhere` after the other task drops. A design choice; step 5 logged decision 5 (gate, cheap): B, `--same rN.M=SLUG:PATH`, and `Filed` gets a key `task`.
4. **What happens when the item moves from an open branch to the base?** Repair 46f4ef74: the
   other branches' paths are a fact of their own, `elsewhere`, and `in_tip` keeps its meaning; the
   same-base case is refuted by `PREPARING` (`base.holds` before `propose.holds`) on a world read
   after a fetch. Held: a layer over "a notes line that names another task's item passes"
   (criterion 6): a feature's part whose feature branch has not synced the base passes `base`
   without the landed item, and `elsewhere` no longer lists the ended task. A design choice; step 5 logged decision 6 (gate, cheap): A, the plan's decision kept; that narrow window takes the loud refusal.
5. **Which refs give the branch and the base?** Repair c35b436b, at the cause: the tip by
   `refs/heads/BRANCH`, the base as origin's by a name read with no fetch (the rule of
   `ended_rules`, moved into `bases.py`); `bases.chosen` is not called. Held, and held again after
   the defender's refutation (the landing reads origin's base only, `world.origin`): with no origin
   `heads.cut` cuts from the local base, and the build's own checks read that base
   (`checks_red_places.onto_of`), so an origin-only read calls a readable base unread. A design choice; step 5 logged decision 7 (gate, cheap): A, the plan's decision kept; origin's base only, "not read" with the reason.
6. **Which base proves that an item never landed?** Repair 8889d2b7, at the cause: the clean
   compares with origin's base tip (`world.base` of `ended_cleanup`), not the merge base, with no
   call of `bases.chosen`. Held: a path present on the base can be a different defect, and with no
   base there is no merge base to say what the branch adds. A design choice; step 5 logged decision 8 (gate, checkable): B, the same text counts as landed, and with no base no item is named.
7. **What sends the notice when the worktree is gone?** Refuted: only `lem land clean` and `lem
   uninstall` remove a task's worktree (`clean.swept`, `cli/uninstall/repos.py`), and an open
   task's cleanup is not due while its pull request is open (`phases`). Settled, settled by the
   two, not checked by the review.
8. **What lets the builder say where two changes meet?** Repair 263c32be: `lem task overlaps`
   gives each file's changed `lines` (a new method of the git changes port), and rule 9's report
   gets the part "where my change meets another open task's". Held: a layer over "the report says
   where changes meet" (criterion 5); the lines are of the other branch's merge base, another
   version of the file than the builder's, and the fast track's report form does not get the part.
   A design choice; step 5 logged decision 9 (gate, checkable): B, each range with its function's name, and the fast track's report gets the part.
9. **Where do the fast track's lines go in the notes?** Repair 37c94cf9: under `## Worth a look`,
   never before the first heading (`propose_lines.called`, `pr_notes.tail`). Settled, settled by
   the two, not checked by the review.

Mechanisms the repairs added, with the decision each sits on and the reviewer's word:

- the wider shelf of `lem land file` (1): on "other open branches' items count as open items",
  criterion 6; held, layer over it.
- the `text` key of an item of another branch (2): on the branch-access rule, criterion 5; held,
  layer over it.
- the key `SLUG:PATH` (3): it changed the decision "one path is one item", which rested on the
  planner's choice alone; at the cause.
- the fact `elsewhere` at the proposal (4): on "a notes line that names another task's item
  passes", criterion 6; held, layer over it.
- the origin-only base by a name read with no fetch (5): it changed the plan's call of
  `bases.chosen`; at the cause.
- the comparison with origin's base tip in the clean (6): it changed the merge-base comparison;
  at the cause.
- the `lines` of each file in common, a new method of the git changes port (8): on "the report
  says where changes meet", criterion 5; held, layer over it.

No addition was refused as unpriced.

What changed in the plan: Task 1 (5, 8), Task 2 (1, 2, 3, 4), Task 3 (6), Task 4 (8, 9). The
ladder's picks after the talk changed Task 2 (decisions 3, 4 and 5), Task 3 (decision 8), and
Tasks 1 and 4 (decision 9); decisions 6 and 7 keep the plan's text.

## Decisions of the plan

- **The command is `lem task overlaps`, under `task`.** It reads tasks and their branches, as
  `lem task list` and `may-start` do; `land` holds the landing's steps. Rests on
  `src/lem/cli/task/verbs.py`.
- **Exact paths, and a folder by its trailing `/`.** A plan names files; a folder match without
  the slash would name `shop/export.py` for a plan that names `shop/exports/`. Rests on the plan
  form of `stages/plan.md`, step 1, "the files it expects to touch".
- **No fetch.** The command reads the branches as this machine has them, origin's as last fetched.
  A fetch for each brief would add a network wait to each builder's start; a branch that is not
  here is named with its reason (criterion 3). Rests on the cost rule of `AGENTS.md`, "what it
  costs a developer on a small task".
- **The pull request takes the overlap from the report.** The landing already writes the notes
  from `report.md` and the fast track's builder's reply (`stages/land.md`, step 6), so the lines
  ride on "worth a look" and need no new heading, no new gate and no new record.
- **The unlanded items are named at `lem land clean`.** Every dropped task takes it, whether the
  owner dropped it in a session or closed its pull request on GitHub, and it runs while the branch
  is still there.
- **The board stays as it is.** Its `filed_of` reads the same facts for the page, and a move of it
  into the app is a refactor outside the task (rule 6 of `agents/lem-builder.md`).
- **A brief with no other task has no line.** An empty line about other tasks costs every brief a
  line that says nothing.
- **The facts never stop or queue a task.** The ruling "An ask waits for another task when it
  needs that task's result, not when it names the same code" stands; the line only lets the
  builder keep clear. "Lem is a companion, not a gate".
- **The cost.** One merge base and one diff for each other open task with a branch, each time a
  brief is written, and the same for each `alike` (unmeasured estimate: about 14 git calls with the
  7 open tasks of 2026-11-29 17:06, `lem task list`).

## What it will not verify

- That a builder told of another task avoids the clash: a stage text has no test. A real task
  with two open tasks on one file shows it, and the commit says so.
- Branches on another machine: the command reads this machine's refs only (criterion 3 names
  them).
