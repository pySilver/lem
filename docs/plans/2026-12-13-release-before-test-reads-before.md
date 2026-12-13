# The cases of the release before read BEFORE

careful: yes, because "A pull request says green when it should not: ... or the bar went lower" is in reach: the plan changes which release two guards of the two-release rule read, and criterion 2 lets the case of an open's line accept one more row than today, so a wrong change here lowers the bar of every landing.

## Acceptance criteria

Size: full, because two guards of the two-release rule change which release they read and what one of them accepts.

1. The two checks that an older Lem still reads what main writes (the one for a `/lem new` that waits before its task exists, and the one for a split task) take the older release from `BEFORE`, never from the plugin's version, so on main right after the 0.4.32 release commit they both run Lem 0.4.31, and the waiting-`/lem new` check goes green again.
   - no test: the change is these two contract cases; laid over the base they carry it whole, and the landing's contract level runs both (both pass at BEFORE 0.4.31; on the base the open-line case fails, since it reads v0.4.32)
2. The check that an older Lem reads a workspace with a waiting request the same way it reads a plain one passes whether or not that older Lem knows about waiting requests: the only difference it accepts is the request's own row, and everything else must match (the task export-notes, its stage "shaping", and no record it can't read).
   1. Today `BEFORE` is 0.4.31, which knows no line: the look of the workspace with S's line and the look of the plain workspace are the same.
   2. The release 0.4.33 moves `BEFORE` to 0.4.32, which shows S's line as a row of what waits.
   3. The case still passes: both workspaces show the task export-notes, in `shaping`, with nothing unread, and the lined one shows S's line in addition.
   - no test: the change is the open-line contract case itself; laid over the base it carries the change whole; its rule for the line's row passed with BEFORE set to 0.4.32 in a probe, and that run showed S's one row
3. The two cases still fail when the release before reads a record wrong: when the release before's look of the lined workspace loses the row of export-notes, or its survey gives a record as unread, the case of an open's line fails.
   - no test: the change is the open-line contract case itself; laid over the base it carries the change whole; in a probe it failed when the release before's look lost export-notes' row or gave a record as unread, at both 0.4.31 and 0.4.32

## Tasks

1. **The two cases read `BEFORE`, through one helper.** Serves criteria 1, 2 and 3. Files: `tests/contract/test_open_line_read_by_release.py`, `tests/contract/test_split_read_by_release.py`, `tests/unit/store/before.py`, and one helper module beside `before.py` (or in `tests/fakes/`, by where the other helpers of `tests/` live). Built by the tester (`lem-tester`): the task changes test files only, and a builder edits no test.
   - One helper gives the tree of the tag `vBEFORE` (the folders a case names, extracted from `git archive` into a folder the case gives), with the refusal both cases have today (`git fetch --tags`). Both cases call it in place of their own `tag_tree` and `tag_src`, and neither imports `named` of `lem.kernel.release` for the tag any more. `move_before.py` keeps its own archive: it reads the tag of the release it is given, not `BEFORE`.
   - The case of an open's line asserts what the release before reads in its own right, not only as the twin's equal (question 2 of the talk): in each workspace, `readable` is `[export-notes]`, `unread` is empty and `statuses` is `["shaping"]`; and the plain look's `waiting` holds export-notes' row (its `no_session` row today, `task` export-notes). A wrong read that both workspaces share then fails.
   - It compares the two looks with one exact rule for the line's own part, and full equality for the rest (questions 3 and 4). When the release before's look of the lined workspace has no `lines` key (0.4.31, which knows no line), the two looks are equal, as the assertion asks today. When it has the key (0.4.32 and later): the plain look's `lines` is empty; the lined look's `lines` is exactly one row, S's (`session` SESSION, `pane` PANE, `request` SLUG); the lined `count` is the plain `count` plus 1; the lined `say`, split into lines, is one first line that begins `SLUG: ` followed by every line of the plain `say` (`said.said` at v0.4.32 puts each line's sentence first and keeps every row and warning after it, so a warning of an unread line file still differs); and every other key of `waiting` is equal. The line shows in the child because its `agtermctl` gets no socket (`tests/conftest.py` clears `AGTERM_`, and agterm with no list shows every line: `line_looks.name_of` at v0.4.32); the docstring says so, so a release that hides the row there fails on the one-row rule instead of passing by equality.
   - `## The bar` names the file and its reason (question 5).
   - The docstrings say the release they read is `BEFORE`'s; the docstring of `before.py` names both cases among the readers of its tag.
   - Checks of the run, reported and not committed: the two cases pass at `BEFORE` 0.4.31; in a throwaway copy (`TASK_DIR/break-copy`), the case of an open's line passes with `BEFORE` set to 0.4.32 (criterion 2), and the report shows the lined look's one row of S from that run, so the check exercised the row; it fails on a row of `lines` that is not S's, on a `count` or a `say` that differs by more than that row, on both workspaces read as another status, and on each break of criterion 3 and on a row other than the line's own; the case of a split fails when the release before cannot read a part's record.

## Plan talk

Who argued the plan: the reviewer, Codex, GPT 6.3 Astra at high (its status line; seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`, another family than the defender); the defender, Claude Code, Opus 5.5 at high (its status line). Six turns, within the bound of 18. The turns are in `talk-turns.md` of the task directory.

The say-back agreed with the approved criteria and with the code of the worktree, so there is no question 1.

2. **What rejects the same wrong read in both workspaces?** The case compared the two workspaces only with each other, so both read as another status, or both without export-notes' row, passed. Settled: repaired in bcfda94cf, task 1 asserts `readable`, `unread`, `statuses` and export-notes' row in their own right; the reviewer: closed, at the cause (`app/owner/scope.py` GROUPS maps the row to `no_session` at both tags). Settled by the two, not checked by the review.
3. **What proves that 0.4.32 shows S's row in the check of criterion 2?** With a terminal that lists sessions, `line_looks.name_of` at v0.4.32 hides S, and equal looks then passed with no row. Settled: repaired in bcfda94cf, a one-row rule for S whenever the release before's look has a `lines` key, with the no-socket `agtermctl` of the child named; it held once on two inputs, and the defender's refutation closed it: a live `AGT_SOCKET` is not set by agterm here (no `AGT_` variable in either pane) and gives only a red, never a green; a line of another `kind` is an input of this checkout's writer, which the release before shows as written (`LineKind` is a `Literal` at v0.4.32), outside criteria 2 and 3. The reviewer: closed, at the cause, and it corrected one cite of the defender: `tests/unit/sessions/test_shape_place.py` writes no line (no `AGTERM_PANE_ID`), so no test checks the stored kind of a place line. Settled by the two, not checked by the review.
4. **How does the comparison pass at v0.4.32, where `count` and `say` change too?** `listing.waiting_of` adds 1 to `count`, and `said.said` puts the line's sentence before the rows and warnings. Settled: repaired in bcfda94cf, `count` plus 1 and `say` as one first line of `SLUG: ` before the whole plain `say`, every other key equal; the reviewer: closed, at the cause. Settled by the two, not checked by the review.
5. **Where does the review find the reason for the weaker assertion?** `stages/plan.md`, step 1, and `prompts/review.md`, step 7, look under `## The bar`. Settled: repaired in bcfda94cf with that section; the reviewer: closed, at the cause. Settled by the two, not checked by the review.

Mechanisms the repairs added: none; each repair is an assertion of task 1, on decision 3 (the line's own row), which rests on approved criterion 2. Raised after the first turn: none. Refused as unpriced: none.

What changed in the plan, all in task 1: the case's own assertions of each workspace (question 2), the exact rule for the line's row, `count` and `say` (questions 3 and 4), the run check at `BEFORE` 0.4.32 reports S's row (question 3), and the section `## The bar` (question 5).

Outside defects the talk found, for the report: `tests/conftest.py` clears `AGTERM_` but keeps agterm's older `AGT_SOCKET`, which reaches a real `agtermctl` from any test that runs it; and no test checks the stored kind of a place line.

## Decisions

- The tester builds the one task, since the change is test files only (rule 3 of the builder's standing rules: a builder commits and edits no test). Rests on `agents/lem-builder.md`, rule 3.
- `BEFORE` is the source, as the owner's ask names, and as `tests/unit/store/` and `tests/contract/test_settings_source.py` read it already; C087 of `tests/unit/store/test_release_before.py` keeps reading `plugin.json`'s version, since it checks `BEFORE` against it.
- The case of an open's line allows the line's own row, so that it does not turn red again at the next release, when `BEFORE` becomes 0.4.32, a release that shows the line (a969e85d9 is in v0.4.32: `git tag --contains a969e85d9`). Pinning the case to v0.4.31 by name would keep its old assertion, but goes against the ask's one source.

## The bar

- tests/contract/test_open_line_read_by_release.py: the exact equality of the two looks assumed a release before that knows no line; from `BEFORE` 0.4.32 on, the release before shows S's line by design (approved criterion 2), so the case accepts that one row, its `count` and its first line of `say`, and nothing else, and it gains the assertions of question 2 that the equality did not make.

## Not verified

- Between two releases `BEFORE` names the release before the last published one (0.4.31 while 0.4.32 is published and `main` builds 0.4.33): the cases then read a release one step older than the one a user of the last release runs. The plan keeps the suite's one convention, the release step's (AGENTS.md, "A release", step 2), and the report names it as an outside defect for the owner.
- The journeys and browser levels: no case there reads a tag (`grep` for `archive` and `named(` under `tests/`).
