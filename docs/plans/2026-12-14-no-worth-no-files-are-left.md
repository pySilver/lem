# No `worth: no` file is left, and none is written again

careful: yes, because task 1 changes when `propose` lets a branch go on after an item a review
filed left the tip, which reaches the topic "The landing lets through a change that should not
land: one the checks or the review did not pass".

The owner's pick A3 of 2026-12-13 (a0423c88b): a defect under the bar gets no backlog file, only a
line with its reason under "Seen, not filed". Eight `worth: no` items are still in `docs/backlog/`.

## Acceptance criteria

Size: full, because the change touches the landing's filing step, the reviewer's verdict, the agent texts and nine backlog items.

1. The repository's backlog holds no `worth: no` item: on the branch,
   `grep -l '^worth: *no' docs/backlog/*.md` prints nothing. Each of the eight items is gone, or
   stays with `worth: later` when it names a defect over the bar after all, with the reason in
   its commit.
2. A builder that fixes in the change a defect that this landing filed as an item, and removes
   that item, gets past `propose` once it records the fix; a removal with no such record still
   stops at `item-gone`, whose fix names `--again`, `--fixed` and `--seen`, never `worth: no`:
   1. Review round 2 of task T files finding r2.1 as `docs/backlog/x.md`, `worth: later`.
   2. A builder fixes the defect in commit C and removes `docs/backlog/x.md`.
   3. `propose` stops at `item-gone` for r2.1.
   4. `lem land file T --fixed r2.1=C` records that C fixed r2.1.
   5. `propose` goes on, and the pull request lists r2.1 under "Fixed on the way" with C.
3. An item that this landing filed and that the owner calls under the bar leaves the branch with
   no `worth: no` file: a builder removes it, and `lem land file T --seen r1.4 --why "the owner:
   the Criteria tab shows his answer"` makes r1.4 a line under "Seen, not filed" with that reason.
   `propose` then goes on with no `item-gone`.
4. A proposal that the reviewer refutes gets no item: the retro's proposal "retro of 2026-12-20
   #3" ("Add a lesson on the plan talk"), refuted with the reason "a first-time lesson", writes no
   file in `.lem/state/backlog/`; `lem proposals list` gives the proposal with its reason and the
   owner's notes on it, and the night's and the retro's message names it as refuted with no
   item. Lem 0.4.32 still reads the judgment that the new code writes.
5. No text of Lem tells an agent to write a `worth: no` item: an item that an agent files says
   `worth: later`, and only a person writes a `worth: no` item, by hand.

## Tasks

1. **`lem land file --fixed` and `--seen`** (criteria 2, 3; tests after: the place where the
   record changes decides where its test goes). Cause of the refusal on #387: `propose_filed.lost`
   counts each place `item` or `same` whose item is not at the tip, and nothing could tell Lem
   that the change fixed the defect, so the session's one way on was the refusal's fix text, "the
   item stays with `worth: no`" (`src/lem/model/landing/propose_filed.py:gone`), which commit
   278adae77 of #387 took. Add two words to `lem land file`, which run where `file` or `propose`
   is due, as `--again` does (`app/landing/filing_step.py`):
   - `--fixed rN.M=COMMIT`: refused unless rN.M has a place `item` or `same` of this landing,
     its item is not at the tip, and COMMIT is a commit of the task's branch (between the merge
     base and the tip). The place becomes `Filed(disposition="cheap-fixed", commit=COMMIT,
     line=...)`, which the pull request shows under "Fixed on the way" (`pr_words.mended`).
   - `--seen rN.M --why "REASON"`: refused unless rN.M has a place `item` or `same` of this
     landing and its item is not at the tip, and refused with an empty reason. The place becomes
     `Filed(disposition="seen", line=...)` with the reason after `under:`, under "Seen, not
     filed".
   Neither writes or commits a file, and neither asks Jev. Both keep the record's form: the
   dispositions `cheap-fixed` and `seen` and the keys `commit` and `line` exist in the `Filed`
   of 0.4.32 (`src/lem/records/landing/review.py`). The fix text of `item-gone`, in both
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
   `addons/scan/told.py` (`INTRO`, `message_of`). The item's text names the readers and the
   notes' store (`refuted_notes.py`). The landing removes the item itself (the task's own item).
3. **The agent texts say that no agent writes a `worth: no` item** (criteria 3, 5, and the texts
   of criterion 4). Files and what in each is false:
   - `skills/lem/stages/land.md`, step 5 (around "An item the owner does not want stays, with
     `worth: no`"): the item leaves, and `--fixed` or `--seen` records its finding;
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
   `docs(backlog): ...`, whose body names each item and its reason. For
   `a-picture-that-only-task-md-or-another-kept-document-names-is-cut.md`, check that
   `permitted.named_pictures` on the base holds the fix before its removal.
5. **The documents** (the writer). `docs/night.md` (line 35: "Each refuted proposal becomes an
   item with `worth: no`"), `docs/board.md` (the "Decided against" group of the Backlog view: it
   shows only older items now), `docs/free-hour.md` (line 79), `docs/pull-request.md` ("Fixed on
   the way" and "Seen, not filed" take a finding recorded with `--fixed` or `--seen`; "Filed as
   not worth it" lists a person's item only), and any page that names `item-gone` or the words of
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
- **Two words, not one**: a fixed defect shows under "Fixed on the way" with its commit, and a
  defect the owner calls under the bar shows under "Seen, not filed" with its reason, as the
  ruling of 2026-12-13 gives an under defect. One word would put a fixed defect under "Seen, not
  filed".
- **No guard that refuses a `worth: no` item an agent adds**: the two sources were texts, which
  tasks 1 and 3 change; a person may still write such an item, and Lem's readers keep reading
  it.

## What this plan does not verify

- That no session writes a `worth: no` item by hand against the texts: no check reads who wrote an
  item.
