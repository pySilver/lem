# No `worth: no` file is left, and none is written again

careful: yes, because task 1 changes when `propose` lets a branch go on after an item a review
filed left the tip, which reaches the topic "The landing lets through a change that should not
land: one the checks or the review did not pass".

The owner's pick A3 of 2026-12-13 (a0423c88b): a defect under the bar gets no backlog file, only a
line with its reason under "Seen, not filed". Eight `worth: no` items are still in `docs/backlog/`.

## Acceptance criteria

Size: full, because the change touches the landing's filing step, the reviewer's verdict, the agent texts and nine backlog items.

1. The repository's backlog holds no item marked as decided against (`worth: no`): on the
   branch, `grep -l '^worth: *no' docs/backlog/*.md` prints nothing. Each of the eight items is
   gone, or stays with `worth: later` when its defect is over the bar of the owner's ruling (it
   happens today and confuses a user, breaks a contract, damages data or costs money); the commit
   and the pull request name each of the eight with what happened to it and its reason.
   - no test: the change deletes eight documents of docs/backlog/ and no code; the criterion's grep shows the result, and the eight reasons are words of the commit 362424dbb and of the landing's notes under "## Decisions", which the fold "Decided without a person" reads with code this change does not touch
2. When a branch fixes a defect that its own review filed as a backlog item and removes that item,
   the task's session records which commit fixed it (`lem land file T --fixed r2.1=C`), with no
   question to the owner, and the pull request lists the defect under "Seen, not filed" with
   "fixed in this change by C", since "Fixed on the way" holds only cheap defects; a removal with
   no recorded fix stops the landing before its pull request (`item-gone`), with a message that
   names the three ways on (put the item back, record the fix, or record it as seen under the
   bar), and none of them is a `worth: no` file:
   1. Review round 2 of task T files its should r2.1 as `docs/backlog/x.md`, `worth: later`.
   2. A builder fixes the defect in commit C and removes `docs/backlog/x.md`.
   3. `propose` stops at `item-gone` for r2.1, and its message names the three ways on.
   4. The session runs `lem land file T --fixed r2.1=C`.
   5. `propose` goes on, and the pull request's "Seen, not filed" has the line of r2.1 with
      "fixed in this change by C".
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_review.py::test_a_should_whose_item_left_stops_the_proposal_until_its_fix_or_his_reason_is_recorded[fixed]` in `tests/journeys/landing/test_review.py`
3. When the owner says that a defect this branch's review filed as an item is under the bar, a
   builder removes the item, the task's session records his reason (`lem land file T --seen r1.4
   --why "the owner: under the bar, since the task page's Criteria tab already shows his
   answer"`), the pull request shows r1.4 as one line under "Seen, not filed" with a reason a
   reader of the pull request understands, no `worth: no` file is written, and the landing goes on
   with no stop.
   - test: `.venv/bin/python -I -B tests --level journeys tests/journeys/landing/test_review.py::test_a_should_whose_item_left_stops_the_proposal_until_its_fix_or_his_reason_is_recorded[seen]` in `tests/journeys/landing/test_review.py`
4. A proposal of the night, the retro or the scan that the reviewer refutes (rejects) gets no
   backlog file: "retro of 2026-12-20 #3" ("Add a lesson on the plan talk"), refuted with the
   reason "a first-time lesson", writes no file in `.lem/state/backlog/`; `lem proposals list`
   still gives it with that reason and the owner's notes, the night's, the retro's and the scan's
   message name it as refuted with no item, and the release before this change (Lem 0.4.33) still
   reads what the new code writes.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_refuted_notes.py::test_his_note_on_a_refuted_proposal_whose_item_is_gone_is_kept_and_listed` in `tests/unit/addons/flow/test_refuted_notes.py`
5. No text of Lem tells an agent to write a `worth: no` item: an item that an agent files says
   `worth: later`, and only a person writes a `worth: no` item, by hand.
   - no test: a change of texts for agents (agents/lem-builder.md rule 6, skills/lem/stages/land.md, learn.md, status.md, skills/lem/prompts/merge.md, landing-item.md, proposals.md); the test of a stage file is a real task, and #387 (278adae77) and #389 (b09812d8d) showed the need

## Tasks

1. **`lem land file --fixed` and `--seen`** (criteria 2, 3; tests after: the place where the
   record changes decides where its test goes). Cause of the refusal on #387: `propose_filed.lost`
   counts each place `item` or `same` whose item is not at the tip, and nothing could tell Lem
   that the change fixed the defect, so the session's one way on was the refusal's fix text, "the
   item stays with `worth: no`" (`src/lem/model/landing/propose_filed.py:gone`), which commit
   278adae77 of #387 took. Add two words to `lem land file`, which run where `file` or `propose`
   is due, as `--again` does (`app/landing/filing_step.py`):
   - `--fixed rN.M=COMMIT`: refused unless rN.M has a place `item` or `same` of this landing
     whose item is not held now, and COMMIT is a commit after the tip of the review that found
     rN.M, up to the branch's tip, that changes a path outside the backlog folder (so the commit
     that filed or removed the item is never the fix; talk question 2). "Not held now" is one
     rule for both words and both steps: `Holders.holds(filed_key(place))` is false, the rule
     `propose_filed.kept` and `Shelf.holds` share, so a `same` place whose item another open
     task's branch still adds is held, and a file the own branch adds at a landed item's path
     holds nothing (talk question 3). The place becomes `Filed(disposition="seen", commit=COMMIT, line=...)`,
     the line ending "fixed in this change by COMMIT", which the pull request shows under "Seen,
     not filed" (decision 6: "Fixed on the way" holds only cheap defects). `pr_outside.worded`
     uses the recorded line, and `pr_outside.defects_of` takes a should of the change whose place
     is `seen`, which it drops today: the case of #387 was a should over the bar.
   - `--seen rN.M --why "REASON"`: refused unless rN.M has a place `item` or `same` of this
     landing whose item is not held now (the rule above), and refused with an empty reason. The place becomes
     `Filed(disposition="seen", line=...)` with the reason after `under:`, under "Seen, not
     filed".
   Neither writes or commits a file, and neither asks Jev. Both keep the record's form: the
   disposition `seen` and the keys `commit` and `line` exist in the `Filed` of 0.4.33
   (`src/lem/records/landing/review.py`). The fix text of `item-gone`, in both
   `propose_filed.gone` and `filing_flags.gone_refused`, names `--again` and `--fixed` and
   `--seen`, and no `worth: no`. Files: `src/lem/model/landing/filing_flags.py`, `filing.py`,
   `filing_asks.py`, `propose_filed.py`, `src/lem/app/landing/filing.py`, `filing_step.py`, the
   command line of `lem land file` under `src/lem/cli/`, and `pr_outside.py` or `pr_words.py`
   when the line needs it. A case: a landing record with r2.1 filed as an item, the item gone
   from the tip, then `--fixed` and `propose`'s `gone` returns None.
2. **A refuted proposal gets no item** (criterion 4; tests after). The step of
   `docs/backlog/the-reviewer-still-writes-a-worth-no-item-for-each-refuted-proposal.md`, as it
   says: stop the file in `src/lem/addons/proposals/planning.py` (`refuted_items`,
   `refuted_item`, `fresh_name`), keep `Judgment.decided_against` as an empty tuple so the release
   before still reads a judgment, keep the readers of the older files (`heads.refuted_items`,
   `notes_listed.refuted_items`, `told_plan.py`), and change the told messages:
   `addons/proposals/told_text.py` (`HEAD`, `refuted_of`), `told_message.py` (`message_of`) and
   `addons/scan/told.py` (`INTRO`, `message_of`), so that each names a refuted proposal with no
   item; the scan's message promises no note, since the scan's notes are never imported. The
   night's and the retro's message promise a note on a refuted proposal only in a send that
   `notes_open.opened` reads, one with a proposal that an undecided item names; a send whose
   proposals were all refuted promises no note, as today no such thread is read (talk question
   6). The existing case
   `tests/unit/addons/flow/test_refuted_notes.py::test_his_note_on_a_refuted_proposal_whose_item_is_gone_is_kept_and_listed`
   is this task's: its setup that finds and unlinks the refuted item
   (`heads.refuted_items(...)[THIRD]`) goes, since no item is written, and it checks that no
   file of the reviewer's backlog folder names THIRD; its check that the note reaches
   `lem proposals list` stays (talk question 7). The
   item's text names the readers and the notes' store (`refuted_notes.py`). Lem 0.4.33 is the
   release before (its `src/lem/addons/proposals` and `src/lem/addons/scan` are those of 0.4.32,
   by `git diff v0.4.32 v0.4.33`). The landing removes the item itself (the task's own item).
3. **The agent texts say that no agent writes a `worth: no` item** (criteria 3, 5, and the texts
   of criterion 4). Files and what in each is false:
   - `skills/lem/stages/land.md`, step 5 (around "An item the owner does not want stays, with
     `worth: no`"): the item leaves, and `--fixed` or `--seen` records its finding; and the
     sentence that a should over the bar is "never under Seen, not filed" makes room for a
     should whose item the change fixed or the owner set aside; before `--seen`, the session
     logs his word as his decision, `lem decisions log SLUG --by owner` with its proof
     (`--typed` or `--reply`), which names rN.M (talk question 5);
   - `skills/lem/stages/land.md`, step 6, `## Left open` (and the fast track's lines before the
     first heading, which `propose_lines.called` reads too): a should whose finding was recorded
     with `--fixed` or `--seen` is no longer left open, so its entry leaves the notes, and the
     pull request's "Seen, not filed" gives its line from the record; an entry kept there names
     an item that is gone, and `propose_lines.bare` refuses it (`no-bar-call`), which is right
     (talk question 4);
   - `skills/lem/prompts/merge.md`, step 6 and its Call rule on "Seen, not filed": a line that
     ends "fixed in this change by C" is checked against the diff of C, and a C that does not fix
     that defect is a call; a line recorded with `--seen` whose finding a decision of the
     owner's in the record names (`--by owner`) is his call, not a call of the merge agent's
     (talk questions 2 and 5);
   - `skills/lem/prompts/landing-item.md`, step 1: the same sentence;
   - `agents/lem-builder.md`, rule 6, "The item format": "or asks an agent to file" goes, so an
     item that an agent writes says `worth: later`, and a person's own item may say `worth: no`;
   - `skills/lem/prompts/proposals.md`, `skills/lem/stages/learn.md`,
     `skills/lem/stages/status.md`: a refuted proposal is no item;
   - `skills/lem/stages/land-repair.md`, `skills/lem/prompts/merge.md`, `small.md`,
     `landing-polish.md`, `polish.md`: read each sentence on `worth: no`; one that lets an agent
     write such an item is changed, one that reads a person's item stays.
4. **The eight items leave the backlog** (criterion 1). Each of
   `grep -l '^worth: *no' docs/backlog/*.md` is read against the bar of rule 6 of
   `agents/lem-builder.md`; each whose own text says why it is under the bar, or that the defect
   is fixed, is removed; one that names a defect over the bar after all stays with
   `worth: later`, its `Decided against:` line gone, and the commit says why. One commit,
   `docs(backlog): ...`, whose body names each item and its reason; the builder's report gives
   the same eight lines, which the lead copies into the report's decisions and the landing's
   notes put under `## Decisions`, so the pull request's fold "Decided without a person" names
   each (`src/lem/app/landing/pr_folds.py`). For
   `a-picture-that-only-task-md-or-another-kept-document-names-is-cut.md`, check that
   `permitted.named_pictures` on the base holds the fix before its removal.
5. **The documents** (the writer). `docs/night.md` (line 35: "Each refuted proposal becomes an
   item with `worth: no`"), `docs/board.md` (the "Decided against" group of the Backlog view: it
   shows only older items now), `docs/free-hour.md` (line 79), `docs/scan.md` (a refuted
   proposal has no item), `docs/pull-request.md` ("Seen, not filed" takes a finding recorded
   with `--fixed`, "fixed in this change by COMMIT", or with `--seen` and its reason; "Fixed on
   the way" stays the cheap defects; "Filed as not worth it" lists a person's item only), and any page that names `item-gone` or the words of
   `lem land file`.

One rule the tasks share: the two words are `--fixed rN.M=COMMIT` and `--seen rN.M --why
"REASON"`, as task 1 names them; tasks 3 and 5 use them as task 1 builds them.

## Decisions

- **The path that still wrote `worth: no`**, read in the commits: the four items the ask names as
  filed after a0423c88b are two of each kind. 9f32aabfd and 03858e95f are ancestors of a0423c88b
  (`git merge-base --is-ancestor`), so they came before the rule. 9116e8942 merged at 12:56 on
  2026-12-13, before Lem 0.4.32 was installed at 13:04 (`/opt/homebrew/Cellar/lem/0.4.32`), so
  `lem land file` of 0.4.31 wrote it. Two came after the release, both by hand in a session:
  b09812d8d of #389 set an item to `worth: no` on the owner's word that it was under the bar, as
  `stages/land.md` step 5 tells ("An item the owner does not want stays, with `worth: no`"); and
  278adae77 of #387 did the same after the `item-gone` refusal, as its fix text tells. Tasks 1 and
  3 close both sources; task 2 closes the reviewer's.
- **Two words, not one**: `--fixed` names the commit and checks it is on the branch, and
  `--seen` names the owner's reason; both end as a line under "Seen, not filed" (decision 6),
  each in its own words, so a reader of the pull request tells a fixed defect from one set
  aside.
- **The criteria after the personas' read**: criterion 3 by the dialectic (decision 3), 4 and 2
  by the experts (decisions 4 and 6), 1 by the lead when the experts split on one clause
  (decision 5).
- **No guard that refuses a `worth: no` item an agent adds**: the two sources were texts, which
  tasks 1 and 3 change; a person may still write such an item, and Lem's readers keep reading
  it.

## What this plan does not verify

- That no session writes a `worth: no` item by hand against the texts: no check reads who wrote an
  item.

## Plan talk

Who argued the plan:

- the reviewer: Codex, GPT 6.3 Astra at high (its pane's status line: "GPT 6.3 Astra high"), the
  seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`; another family than the defender's;
- the defender: Claude Code, Opus 5.5 at high (its pane's status line: "Opus 5.5 high").

Six turns, six questions; the reviewer's say-back agreed with the criteria and the code, so there
is no question 1. The turns are in the task directory's `talk-turns.md`.

The list, as the reviewer gave it:

2. **`--fixed` takes any commit of the branch as the fix** (task 1). A design choice. The repair
   (714b247be) took a COMMIT after the tip of the review that found rN.M that changes a path
   outside the backlog folder, and gave the merge agent the check of a "fixed in this change by
   C" line against C's diff (task 3, merge.md step 6). It held twice: after a rebase
   (`base.py:decide`) R is no ancestor of C', and R..C' takes the base's commits. The two
   positions: the plan's, the tip of the review that found rN.M as the lower bound; the smaller
   one, the merge base with the base as the lower bound. Both keep the path test and the merge
   agent's check. The review's coverage is no check of the claim past `review_due.ROUNDS`
   (`review_cover.gone_on`), so the merge agent's check is the one that always runs. It goes to
   `stages/plan.md`, step 5; its pick is under "The ladder after the talk" below.
3. **"Its item is not at the tip" reads a `same` place of another task's branch wrong** (task 1).
   Settled (714b247be): both words and both steps use `Holders.holds(filed_key(place))`, the rule
   of `propose_filed.kept` and `Shelf.holds`; settled by the two, not checked by the review.
4. **A should recorded as fixed leaves an entry under `## Left open` that `propose_lines.bare`
   refuses** (tasks 1, 3). Settled (714b247be): land.md step 6 takes the entry of a should recorded
   with `--fixed` or `--seen` out of the notes, on both tracks, and the pull request gives its line
   from the record (`pr_notes.standard`, `tail`); settled by the two, not checked by the review.
5. **The merge agent may call the owner on a defect he set aside** (criterion 3, task 3). Settled
   (714b247be): before `--seen`, the session logs his word with `lem decisions log --by owner` and
   its proof, and merge.md step 6 does not call on a `--seen` line whose finding his decision sets
   aside, read by his `chose` and his words (`pr_decisions.line_of`, `OwnerWord.line`); a decision
   that keeps the item gives no such exemption; settled by the two, not checked by the review.
6. **The messages promise a note on a refuted proposal in a thread Lem never reads** (task 2).
   Settled (714b247be): a send whose proposals were all refuted promises no note, since
   `notes_open.opened` reads only a send with an undecided item, as today; settled by the two, not
   checked by the review.
7. **Task 2 breaks `test_refuted_notes.py`** (task 2). Settled (714b247be): task 2 owns the case,
   drops its unlink of the refuted item, and checks that no file names the refuted proposal;
   settled by the two, not checked by the review.

The mechanisms the repairs added:

- the COMMIT test of `--fixed` (question 2): a layer over the decision "Two words", which rests on
  criterion 2; it stays in both positions of the design choice;
- the owner's logged decision before `--seen` and the merge agent's read of it (question 5): a
  layer over the owner's decision of criterion 3, which stays;
- one "held now" rule for both words (question 3): at the cause.

Raised after the first turn and not argued: none. Additions refused as unpriced: none.

What changed in the plan, by task:

- task 1: the COMMIT test of `--fixed` (question 2) and the one "held now" rule of both words
  (question 3);
- task 2: the note promise of the night's and the retro's messages (question 6) and the existing
  case of the refuted notes (question 7);
- task 3: land.md step 6, `## Left open` (question 4), the owner's logged decision before
  `--seen` (question 5), and merge.md step 6 on a fixed line and a set-aside line (questions 2
  and 5).

## The ladder after the talk

- **Question 2, the lower bound of `--fixed`'s COMMIT**: settled at the gate, `cheap` (decision 9
  in `lem decisions list no-worth-no-files-are-left`). The pick is the plan as the talk left it:
  a commit after the tip of the review that found rN.M, up to the branch's tip, that changes a
  path outside the backlog folder. No ruling answers it; the lower bound is one refusal condition
  of task 1 and its unit case, and both positions keep the path test and the merge agent's check,
  so the owner sees the same line either way. The rebase case of the talk (R no ancestor of C')
  stands as the talk left it: the review before the pull request reads it as a claim.
