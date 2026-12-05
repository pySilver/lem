# One bad reply holds back no other reply of its thread

careful: no, because no topic of `flow.topics` is in reach: the change reads the owner's Inbox
replies on a told file of the night's proposals into reviewer items under `.lem/state/backlog/`;
it touches no task record, no landing, no push or merge, no setting and no hook.

## Acceptance criteria

Size: full, because the ask holds three rules in two files: the per-reply read of a told thread, and two readers of his note.

1. One reply of the owner that Lem cannot read holds back no other reply of its thread.
   1. Lem told the owner `night-2026-12-06-1.md`, a thread in his Inbox.
   2. His first reply holds a note on line 14 whose words run `Split this.`, `---`, a blank line, `# Why`: Lem cannot tell whether his notes end there, a fault.
   3. His second reply is the note "too big, split it" on the line of proposal 2.
   4. One look writes "too big, split it" into the item of proposal 2.
   5. The same look gives one problem line, which names the first reply by its id and says why it does not read.
   6. The next look writes nothing again for the second reply, and gives the same problem line for the first.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/addons/flow/test_proposals_notes.py::test_criterion_1_a_reply_lem_cannot_read_holds_back_no_other_reply_of_its_thread` in `tests/unit/addons/flow/test_proposals_notes.py`
2. His note keeps a `>` that he typed at the start of a later line: the note `> Split this.` with the next line `> as the review said` reads "Split this." and "> as the review said", on two lines.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_file_notes.py::test_a_quote_mark_he_typed_at_the_start_of_a_later_line_of_his_note_stays` in `tests/unit/asks/test_file_notes.py`
3. The words a note marks run to their real end when a line of them ends in a double quote: a note on lines 20 to 21 whose words are `He said "wait"` and `and left`, with his words "no", marks `He said "wait"` and `and left`, and his note is "no" alone.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_file_notes.py::test_the_marked_words_run_to_their_real_end_when_a_line_of_them_ends_in_a_quote` in `tests/unit/asks/test_file_notes.py`

## How it works

Each look reads every told thread that still has an undecided item. Inside a thread, it now reads
each new reply of the owner on its own.

```mermaid
flowchart TD
  A["A new reply of the owner in a told thread"] --> B{"Does Lem read its notes?"}
  B -->|"yes"| C["Its notes go into their items, and the reply counts as taken"]
  B -->|"no"| D["One problem line names the reply by its id"]
  D --> E["The reply is not taken, and the next look reads it again"]
  C --> F["The next reply of the thread"]
  E --> F
```

## Tasks

1. **The per-reply read of a told thread** (criterion 1). In `src/lem/addons/proposals/noting.py`,
   `read_one` catches the `Fault` of each reply on its own: the replies that parse are kept, and
   each reply that faults is one problem line, `the reply ID in the thread of NAME: WHY`. A
   `Refusal` or a `Fault` of the thread itself (the Inbox read) stays one line for the thread, as
   today. The return of `read_one` and `read_all` carries both, so `imported` gives the problems
   of both kinds. Update the module docstring, which says "a reply in a form Lem does not read,
   is one problem line, and the other threads go on". Tests in
   `tests/unit/addons/flow/test_proposals_notes.py`: a case with the bad reply of criterion 1 and
   then a good one on proposal 2 (the item holds his note, one problem line names the bad reply's
   id, a second look writes nothing again and gives the same line); update
   `test_a_reply_in_a_form_lem_does_not_read_is_a_problem_and_is_read_again` to the new line. Find
   each reader of `Imported.problems` (`lem proposals list`, `addons/inbox/notes.py`, the board)
   and keep it working with the new line. Run the unit tests of the files changed and of their
   direct callers.
2. **The two readers of his note** (criteria 2 and 3). In `src/lem/model/asks/file_said.py`:
   - `plain` takes the `> ` (or `>`) off the first line of his words only. Before the change,
     read `renderAnnotationEntries` and `commentQuoteLine` of `packages/ui/utils/parser.ts` of
     Plannotator at the tag `v0.29.18` (the source the module docstring cites; read it with
     `gh api` on the repository's contents at that ref, a read only), and confirm that Plannotator
     puts `> ` before the first line of a comment only. When the source shows otherwise, stop and
     say so in the report: criterion 2 then rests on a wrong fact.
   - `quoted` ends the marked words at their real end: from that same source, his words start
     on the `> ` line right after the quote's last line, so the quote ends on the one line that
     ends in `"` with a `>` line after it (with no `>` line, on the one line that ends in `"`).
     Two lines that could each end it are a fault that names the line, since a marked line of the
     told file may start with `>` too: a form the source does not let Lem tell stays a fault,
     never a note read wrong (the module's rule; decision 4 of the task's record).
   - Update the module docstring where it describes the two forms.
   Tests in `tests/unit/asks/test_file_notes.py`: the case of criterion 2, and the case of
   criterion 3 with the words of a label entry too (`[Needs tests] Feedback on: "..."`). Every case
   that is there today stays green.

## Decisions of the plan

- The bad reply stays not taken, and each look names it again: this is the behavior the current
  case `test_a_reply_in_a_form_lem_does_not_read_is_a_problem_and_is_read_again` holds for a
  thread, kept per reply, so that the owner sees the line until the form is read.
- The problem line names the reply as `the reply ID`, the words the skipped lines of the same
  import use (`note 2 of the reply ID: ...`).

## What it will not verify

- A real reply from the Plannotator Inbox of the owner: the cases build the reply text in the form
  the source at `v0.29.18` writes, as the cases of the task before did.
