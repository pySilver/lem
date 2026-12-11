# The pull request's body is a short frame

careful: yes, because the change takes the request, the criteria, the checks, the notes and the
decisions' stories out of the body of every pull request, and a defect there reaches two topics of
the owner's: "A pull request says green when it should not" (a reason it is not green, or a part
the merge agent no longer reads) and "A decision that is the owner's is taken without him, or one
taken for him is missing from the pull request he reads" (a decision's line left out).

## Acceptance criteria

Size: full, because the change touches the body of every pull request on both tracks, the merge's edit of it and the merge agent's read, and two topics of the owner's are in reach.

1. The body of every pull request is a short frame: green or not green with each reason, what the
   owner does, the results, the path of the explainer page (whose picture is a comment of the
   pull request), and one line for each decision; it holds no section of the request, the parts,
   the acceptance criteria, the checks or the notes of the build, and no decision's story.
   1. The task new-suite-from-the-merged-list has a pull request text of 95,157 characters
      today, which GitHub refuses.
   2. `lem land propose new-suite-from-the-merged-list` opens its pull request.
   3. Its body opens with "Not green." and the same reasons, in the same order, as that text of
      95,157 characters has them, then the results and the explainer page, then its 35
      decisions, one line each, and nothing more.
2. Each decision of the task is one line in the body, with who took it, what was picked and why,
   also a decision Lem takes after the pull request opened; its story stays in the task's files.
   1. Decision 25 of new-suite-from-the-merged-list was taken by the dialectic, with a story.
   2. The body holds its one line, and not its story.
   3. Lem logs decision 36 after the pull request opened, and the body on GitHub then holds the
      line of decision 36 too.
3. The agent that judges the merge still reads every part the body no longer holds: the request,
   the acceptance criteria, the checks with each lowered bar, the notes of the build and each
   decision's story, so that green means the same as before the change.
4. A body still too long for GitHub, more than 65,536 characters, goes nowhere, on the first send
   and on every later edit: Lem refuses it before anything is pushed or sent, and says its size
   and what to cut.

## Tasks

1. **The short body** (criteria 1, 2 and 4). `pr_text.body` prints the head, what the owner does,
   the results, the explainers, and the decisions as lines: "Decided without a person" and
   "Decided with the owner" keep their closed folds with each decision's line
   (`pr_folds.told`) and no story (`pr_stories`), and the build notes' `## Decisions` lines stay
   in the first of them. The request (`pr_criteria.request`), the parts, and the track's folds of
   the criteria, the checks and the notes (`pr_standard.blocks`, `pr_fast.blocks`) leave the
   body. The line `Issue: #42` of a task from an issue of GitHub, which `pr_criteria.request`
   puts under the request today, stays in the frame, after the explainers: it is the link of
   the issue and the pull request that `docs/tickets.md` promises at the open, and
   `propose_push.asked` sends no other. The fold of each pick by time's event (`pr_events.blocks`,
   which `pr_head.blocks` puts after the verdict) stays in the head as today: it is a part of
   the reason that names the pick (`pr_events.py`), criterion 1 keeps each reason, and
   `pr_decisions.after` still says the event is "below". A record of Lem 0.4.19 can hold one and
   still propose, since an open task runs on through a release (`d83fde470`,
   `store/task_file.py::read`); the refusal measures the folds with the head, by its part name,
   so a frame that one passes the limit is refused, never sent. The results' line on the lowered bars says no more that each reason is "under the
   checks" (`pr_results.py`): each one the review does not hold is at the head already. Lem still
   composes today's whole text, and publishes it in the task's folder as the details of the
   proposal beside the body, for the merge agent (task 2). `merge_fold.placed` puts a later
   decision's line in its fold as today, with no story: `merge_fold.stories`, and the stories
   `merge_notes.body_of` passes to `merge_picks.placed`, go. The story of a decision logged
   after the proposal is in no file the proposal wrote; the merge agent reads it from the
   record (task 2). The frame is the body of each proposal this change writes. An edit after
   the proposal (`merge_text.edited`) adds its lines to the body GitHub holds, as today, and
   rebuilds nothing: a pull request whose body the release before wrote keeps its folds until
   its next proposal, as a body of Lem 0.4.26 keeps the rule of its heading
   (`tests/unit/landing/test_short_body.py`, its criterion 10 case), and a later decision's line
   goes into its old fold with no story. `merge_picks.missing` counts each line: the body
   lacks a line as many times as the record gives it more often than the body holds it, so a
   later pick whose line is the same as an earlier one's (Yes, No, then Yes again for the same
   reason) gets its own line after the No. The line's form stays (`pr_decisions.line_of`), so a
   body the release before wrote still holds each earlier line once and gets none again. The refusal of a body over 65,536
   characters (`pr_size.refusal`, `propose.written`) stays, measured on the frame alone, with
   its part names where it still names a part of the body; each name, function and module only
   the old folds used goes. The edit's refusal of a body over the limit (`merge_text.fits`) says
   what to cut, as criterion 4 asks, and not "the same reply again" of
   `merge_notes.edit_refusal`, which gives the same body and the same refusal: when its larger
   part is the text on GitHub, the owner's own words there, or a body the release before wrote,
   which the next `lem land propose` replaces with the frame; when it is the merge's lines, a
   defect of Lem for the owner. The text stays waiting on record (`text_waits`, as today), so
   the merge agent's call waits with it (`model/owner/merge_calls.py::calling`).
   Files: `src/lem/app/landing/pr_text.py`, `pr_folds.py`, `pr_standard.py`, `pr_fast.py`,
   `pr_results.py`, `pr_size.py`, `propose.py`, `merge_fold.py`, `merge_text.py`,
   `merge_notes.py`, and the modules the removal
   leaves with no reader. Tests after: where the frame's tests belong depends on how the body's
   blocks are split. The cases of `tests/unit/landing/test_short_body.py` and
   `tests/unit/landing/test_body_size.py` that find a story or a held lowered bar in the body
   change in this task to find it out of the body and in the details file; none is removed
   alone.
2. **The merge agent reads the details** (criterion 3). The merge agent's facts
   (`merge_facts.texts_of`) name the details of task 1 under a new key, `pull_request_details`,
   beside `pull_request_text`, and `skills/lem/prompts/merge.md` says to read them for the
   request, the criteria, the checks with each lowered bar, the notes and the decisions'
   stories, at each place it now sends the agent to the pull request's text for one of them: the
   list of files and the note on `ask` of a brief of Lem 0.4.1; step 1 of "Read" (the folds it
   lists); step 3 (the test the text cites for a criterion); step 4 (the decisions' lines, and
   each decision's story from `lem decisions list SLUG`, which gives each decision of the record
   whole, its story too (`model/decisions/book.py::Listed`), also one logged after the proposal,
   which the details do not hold); and
   step 6 (`## Filed in the backlog`, `## Filed as not worth it`, `## Fixed on the way` and
   `## Seen, not filed`, which are the notes'). The details have a name and a key of their own: the
   proposal publishes them at `pr-details-ROUND-DIGEST.md`, DIGEST the details' own digest, so a
   second proposal of the round whose frame is the same and whose details are not (a changed
   "Worth a look" note) publishes a second file, never other bytes at a published path
   (`kernel/files.py::publish`). `Proposed` keeps their path in a new key `details`, beside
   `text`, default None (the two-release rule of `AGENTS.md`: the release before decodes a
   `Proposed` and passes the key it does not know). Only `propose.opened` writes it:
   `merge_text.confirmed` replaces `text` with the body GitHub gave back and leaves `details`
   as the proposal wrote it, since an edit adds lines to the frame and changes no evidence.
   `merge_facts.texts_of` gives `pull_request_details` from that key, and gives none for a
   proposal with no `details`. The prompt says, in its list of files, that a brief with no
   `pull_request_details` (a proposal of the release before, whose body is the whole text, or a
   brief `merge_brief.published` wrote before the update and keeps for a repeated dispatch,
   which `merge_brief.FOLLOW` sends to the current prompt) has every one of those parts in
   `pull_request_text`, as before. Files:
   `src/lem/app/landing/merge_facts.py`, `skills/lem/prompts/merge.md`, `propose.py` and
   `src/lem/records/landing/propose.py`. Tests after: they follow task 1's details. This task's
   tests own the handoff between the two tasks (criterion 3, and the topic "A pull request says
   green when it should not"): a proposal from a record with a decision's story, a lowered bar
   the review does not hold and a `## Seen, not filed` line in its notes gives a merge brief
   whose `files.pull_request_details` names a file that holds all three, while its
   `pull_request_text` holds none of them; and a `Proposed` of the old form, with no `details`,
   gives a brief with no `pull_request_details` (the two-release rule).
3. **The documents** (the writer). `skills/lem/stages/land-repair.md`, the paragraph "Last, it
   refuses a body of the pull request over GitHub's limit" (from line 186): the notes and the
   other folds are no part of the body any more, so the paragraph says that the refusal comes
   only from a body whose head and decision lines pass the limit, and what the session then does.
   The same paragraph says what the session does with the edit's refusal for size (task 1): it
   tells the owner in one line, with the refusal's why, and waits for his word; it does not give
   the same reply again.
   Each page of `docs/`, `README.md` and the stage and prompt files that lists the sections of
   the pull request's text says the short frame; the writer finds them with `grep -rn "Decided
   without a person\|Notes of the build\|pull request's text" docs README.md skills`.

## Decisions of the plan

- The form of the body is the owner's decision 17 ("Nobody reads those PR in detail", and his
  A1): the explainer page, which a builder writes at each landing and whose picture Lem posts on
  the pull request, is the summary a reader needs, and the body is its frame. It replaces the
  comments of decision 8 and the criteria's rewrites of decisions 4 to 7 and 9 to 16, which the
  plan before it took.
- The decisions keep a line each in the body, and lose their stories: the owner's topic "one taken
  for him is missing from the pull request he reads" asks for each decision, and a line names
  it. "Each decision" of criteria 1 and 2 is what the two folds hold today and nothing more:
  each `Taken` of the record by its line (`pr_decisions.line_of`), each stop of the breaker with
  how it ended (`pr_decisions.breaker_line`), and each line of the notes' `## Decisions` with
  its continuation lines (`pr_folds.parted`). A change of a criterion during the build
  (`pr_changes.lines`) is no decision: it leaves with the fold of the criteria and is in the
  details. In the text of new-suite-from-the-merged-list Lem wrote at its first proposal
  (`pr-1-52334ee1dc6e.md`, 95,155 characters), the fold "Decided without a person" holds 35
  lines, 29 of the record and 6 of the notes, 12,553 characters (`measure_decisions.py` in
  the task directory, 2026-12-11), and "Decided with the owner" one more; its record has 31
  decisions now. The "35 decisions" of criterion 1's case are the owner's approved words: the
  test counts the lines the record and the notes give at its run, never a fixed 35, and runs
  `lem land propose` with the `--title` and `--notes` that `src/lem/cli/land/propose.py`
  requires.
- The refusal of a body over the limit stays as the loud end: the largest record among this
  repository's 194 task folders has 54 decisions (same script), and the head with the results of
  new-suite-from-the-merged-list is 5,599 characters, so a body near 65,536 needs far more
  decisions than any task had; no cut of the body is built for it.
- Lem still writes today's whole text, as the details: the merge agent read the checks' lowered
  bars and each story from it, and a file of the task's folder costs no reader of GitHub anything.

## What it will not verify

- The send to GitHub itself: the forge's create and edit are today's calls, with a shorter body.
  The landing of new-suite-from-the-merged-list on a release that carries this change shows it.
