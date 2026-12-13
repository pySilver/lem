# A defect under the bar gets no backlog file

careful: yes, because the change moves where a defect under the bar shows in the pull request's details and when Jev reads it ("A pull request says green when it should not"), it changes how the owner's Inbox note on a refuted proposal is kept ("A task's record is lost or wrong", and the two-release rule), and it builds a ruling whose new words are in pull request pySilver/lem#362 and not yet on `main` ("A change bends a ruling of the owner").

## Acceptance criteria

Size: full, because the change reaches `lem land file`, the review's read, the reviewer's notes store and the texts of four agents.

1. A landing writes no backlog file for a defect outside the change that the review calls under the bar, and the pull request's details show it under "Seen, not filed" with its reason and Jev's word.
   1. Review round 1 of task `fix-board-tooltip` finds `src/lem/board/views/head.py:title`, "the tooltip repeats the column name", with the call `under: only a reader of the board's HTML meets it`, and no open item holds it.
   2. Jev reads it at 0.31.
   3. `lem land file fix-board-tooltip` writes no file in `docs/backlog/` and makes no commit.
   4. The details of the pull request list "`src/lem/board/views/head.py:title`: the tooltip repeats the column name; under: only a reader of the board's HTML meets it; Jev: 0.31" under "Seen, not filed".
2. A defect that the review calls under the bar and that Jev reads as over the bar is still a `worth: later` item, written before the pull request: in the same run, Jev reads the tooltip defect at 0.88, so `lem land file` writes `docs/backlog/the-tooltip-repeats-the-column-name.md` with `worth: later` in its one commit, the review still covers the tip, and the details list the item under "Filed in the backlog".
3. With Jev turned off in the settings, or when Jev gives no answer, the defect still gets no file, and its line under "Seen, not filed" ends with "Jev: not asked (off in the settings)" or with the reason Jev did not answer.
4. The polish pass and the fast track's builder file no `worth: no` item; a defect they call under the bar is a line of the report under "Seen, not filed", with its place and `under: REASON`, and Jev reads it before the review reads the tip.
   1. The polish pass of task `fix-board-tooltip` sees `src/lem/board/views/panel.py:badge`, "the badge has no title", and calls it `under: only a screen reader meets it`.
   2. It writes that line under `## Seen, not filed` in `report.md` and commits no item.
   3. `lem land read fix-board-tooltip` asks Jev about the line; Jev reads it at 0.82.
   4. The read stops once and names the line with its score: the agent files a `worth: later` item in a commit, or keeps the line with its reason.
   5. The read runs again, does not ask Jev a second time, and the review reads the tip; `propose` does not ask Jev about the same line again.
5. An owner's Inbox note on a refuted proposal whose item file is gone is kept outside the backlog, and `lem proposals list` gives it with the notes of that proposal: the retro of 2026-12-20 refuted its proposal "retro of 2026-12-20 #3", no file in `.lem/state/backlog/` holds it, and the owner's note "keep this one for January" on it is kept and listed, never lost as "the item of retro of 2026-12-20 #3 is gone". A note on a refuted proposal whose item file is there is still written into that file, so the release before reads it as today.
6. The next release stops the reviewer's file for a refuted proposal: this change files that step as a `worth: later` item of `docs/backlog/`, which names the release that has to be out first, so that a note on a report told by the next release still lands in a process of this one.
7. The stage texts, the builder's standing rules and the docs pages say the new rule: a defect under the bar is a line with its reason under "Seen, not filed", and no text says that an agent files a `worth: no` item or that an item is "never deleted".

## How it works

```mermaid
flowchart TD
  A["A defect outside the change"] --> B{"An open item holds it?"}
  B -->|"yes"| R{"The call is over and the item says worth: no?"}
  R -->|"yes"| F
  R -->|"no"| C["The open item's line under its own heading, as today"]
  B -->|"no"| D{"The call"}
  D -->|"cheap"| E["Fixed on the way, or a line"]
  D -->|"over"| F["A worth: later item"]
  D -->|"under"| G{"Jev reads it at 0.7 or more?"}
  G -->|"yes"| F
  G -->|"no, or not asked"| H["A line under Seen, not filed, with its reason and Jev's word"]
```

## Tasks

1. **`lem land file` writes no `worth: no` item** (criteria 1, 2, 3; tests after: where the test sits depends on how the place carries Jev's word). For a defect called `under` that no open item holds, `filing.decide` still plans its `worth: no` item as today, so the two reads of today run on it in their order: Jev's read of whether an open item holds it already (`filing_asks.asks_of` through `judge_same.checked`, which asks only about a planned write), then Jev's read against the bar (`filing_jev.under`, keyed by `propose_jev.item_asked` as today). Only after both, `filing_jev.raised` decides: a read at `OVER_AT` or more writes the item with `worth: later` in the round's commit, as today; every other read drops the planned write and gives `Filed(disposition="seen")` with `line` and `jev` (both keys exist in 0.4.31's `Filed`, so no record form changes). Nothing is written before that decision, and a run cut off before the commit finds the kept read again. An `over` defect, a must-fix the owner merged open, and an over defect whose open item says `worth: no` keep their item of today. The pull request's "Seen, not filed" line of such a defect ends with Jev's word in the form of `propose_marks.ending`. `pr_outside.seen` gives each line once: a defect that two review rounds saw word for word is two findings with one key, so one Jev read and one line, where today the second round found the first round's item. The fix text of the `item-gone` refusal drops "never deleted". `propose` keeps reading `worth: no` items that a branch adds (a person's item, a branch begun before this change). Files: `src/lem/model/landing/filing_place.py`, `filing_plan.py`, `filing_jev.py`, `filing.py`, `src/lem/app/landing/filing.py`, `pr_outside.py`, `pr_placed.py`, and the tests of filing under `tests/unit/landing/`.
2. **The review's read asks Jev about the report's lines** (criterion 4; tests after: the parse of `report.md` decides the test's input). Before the brief, `lem land read` (`app/landing/jev_items.asked`) also asks Jev about each line under `## Seen, not filed` of `report.md` in the task directory that carries `under:`, parsed as `propose_jev.line_asked` parses a notes line, so the key is the one `propose` finds and it asks no second time. A line Jev reads as over stops the read once (`jev_stops.BEFORE_REVIEW`), with a refusal whose fix names the line: file a `worth: later` item in a commit, or keep the line with its reason. A missing `report.md` asks nothing. The same lines go into the review's facts, beside the items a builder filed (`review_facts.gathered`, as `filed_by_others` gives them today), so the review sees what a builder already saw, as it sees a builder's item today: it writes no finding for a defect such a line names, unless its own call is over the bar, which gets an item, and then the line leaves the report (task 4, `land.md` step 6). This sits on the plan's change from a file to a line, which rests on the owner's pick A3; without it the review's finding and the builder's line are two Jev reads with two keys and two lines for one defect. Files: `src/lem/app/landing/jev_items.py`, `src/lem/model/landing/jev_stops.py`, `src/lem/app/landing/review.py`, `src/lem/app/landing/review_facts.py`, and a test beside the review's under `tests/unit/landing/`.
3. **A note on a refuted proposal is kept outside the backlog** (criteria 5, 6; tests after: the store's shape decides the test). In `src/lem/addons/proposals/note_writes.py` (`Shelf.noted`, lines 56 to 61), a note whose proposal has no item file and is refuted in a day record (`DayRecord.refuted`) goes to a new store under `.lem/state/`, a file no reader of 0.4.31 globs (not `night/`, `retros/`, `scans/`, `told/` or `backlog/`), with a struct that is not strict and keys of proposal, reply, number and line so a run cut off after the write keeps one copy; under the lock of the notes, before `took()`. `notes_listed.refuted_one` gives the notes of the file and of the store. A note on a refuted proposal whose file is there is written into that file as today, and the reviewer still writes that file in this release (`planning.py` does not change). Also one `worth: later` item in `docs/backlog/` for the step of the next release: stop the file in `planning.py` (`refuted_items`, `refuted_item`, `fresh_name`), keep `Judgment.decided_against` as an empty tuple, keep the readers of the older files, and change `skills/lem/prompts/proposals.md` and `skills/lem/stages/learn.md`; it says that it waits for the release after 0.4.31 that carries this change. Files: `src/lem/addons/proposals/note_writes.py`, a new module beside `notes_store.py`, `notes_listed.py`, `docs/backlog/`, and a test under `tests/unit/addons/`.
4. **The texts say the new rule** (criterion 7; the writer). Each says that a defect under the bar is a line with its reason under "Seen, not filed", that Jev reads it (at `lem land file`, or at the review's read for a line of the report), and that no agent files a `worth: no` item:
   - `agents/lem-builder.md`, rule 6: "Under the bar?" gives a line under "Seen, not filed" with the reason; the item format keeps `worth: no` and `Decided against:` only for an item a person writes or asks for.
   - `skills/lem/stages/land.md`, step 5 (the `file` paragraph: the item under the bar, Jev's read before the commit, and the line "it is never deleted", which becomes: an item the owner does not want stays with `worth: no` and his reason, his own word) and step 6 (`## Filed as not worth it` lists only an item a person filed; `## Seen, not filed` takes the polish pass's lines with their calls).
   - `skills/lem/stages/polish.md`, `skills/lem/prompts/landing-polish.md`, `skills/lem/prompts/small.md` (step 7 and the reply's line "filed"), `skills/lem/stages/start.md` (the session writes the builder's seen lines under `## Seen, not filed` of `report.md`), `skills/lem/prompts/review.md` (Lem files an item for each `over` defect, and for an `under` one only when Jev reads it over; a defect that a builder's seen line of the facts names gets no finding unless the review calls it over), `skills/lem/prompts/landing-findings.md`, `skills/lem/prompts/landing-item.md`, `skills/lem/prompts/merge.md` (step 6), `skills/lem/stages/land-repair.md` (step 5: the read asks about the report's lines; step 6), `skills/lem/SKILL.md` (the two lines on `worth: no`).
   - `docs/pull-request.md` ("Filed as not worth it", "Seen, not filed" and "A second look by Jev") and `docs/settings.md` (the `[jev]` line on items with `worth: no`).
   - `docs/night.md`, `docs/board.md`, `docs/free-hour.md`, `skills/lem/stages/status.md` and `skills/lem/prompts/proposals.md` stay true in this release: the reviewer still writes the refuted file. Task 3's item changes them with the next release.

## Decisions of the plan

- The ruling's new words stay in pull request pySilver/lem#362, and this change does not edit `docs/rulings/rulings.md`: two branches that write the same bullet conflict. The pull request's details name #362. Rests on: the owner's pick A3 on his page of 2026-12-13 (`.claude/reviews/2026-12-13/backlog-check/owner-answers.json`).
- The reviewer's part takes only its first release here; the stop of the refuted file is task 3's item. Rests on: the ask ("which take two releases so a late Inbox note still lands") and the two-release rule of `AGENTS.md`; 0.4.31 marks a note on a gone item as taken and loses it (`note_writes.py:122-133`).
- The reports that Lem reads for replies stay as today (`notes_open.opened` reads a report only while one of its proposals has a `worth: later` item). The stop of the refuted file changes nothing there, since `worth: no` never counted. Rests on: `notes_open.py:46-50,68-78`.
- An item the owner does not want keeps `worth: no` with his reason: the bar binds Lem's agents only. "Never deleted" leaves the texts, since the ask names that line.
- `propose` and the review's read keep their Jev read of a `worth: no` item a branch adds: a person may still file one, and a branch begun on 0.4.31 may hold one.
- A line of the report that Jev reads over stops the read once, as an item does today; a line always carries its reason, so it does not stop again.

## What it will not verify

- The texts of task 4 have no test: their test is a real task (`AGENTS.md`, "Checks").
- A note that 0.4.31 takes for a report told by the next release: the cross-release run is not reproduced here; criterion 5's test reads the store this release writes.
