# Keep the refused change in the Criteria history

careful: no. The change reorders the reasons of one board function, `took_of` in `src/lem/board/views/criteria/approved.py`, which only the rows of the Criteria tab's fold read. Checked: the pull request's green (`green.counted`, `green.changed`) and its lines (`pr_changes.lines`) read `change_answer.backs_of` and `green_words.taken_over` themselves and call no board code, so no task here can change what the pull request says or whether it is green.

## Acceptance criteria

Size: full, because an autonomous task takes the standard track; the change is one reordered rule of the board and three backlog items.

1. On the Criteria tab, a change of a criterion that the owner refused with his No reads as refused, also when an approval of his came after it, and the change back that Lem made on his No keeps that approval.
   1. The build stops and asks the owner for help. His help changes criterion 2 from "The total shows 70 EUR" to "The total shows 0 EUR" (change 3).
   2. Lem asks his Yes or No on change 3, and he answers No. Lem puts criterion 2 back to "The total shows 70 EUR" (change 4).
   3. He approves the criteria with "The total shows 70 EUR" (approval 2).
   4. The row of change 3 says "You said No, and Lem put it back: no cause of not green".
   5. The row of change 4 says "Approved by you afterwards (approval 2): it is yours, and no cause of not green".
   - no test: the defect is silent, but it reaches no topic: the rows' words are the board's alone, and neither the pull request's green nor its lines read them; the builder checks the case in the real view with a disposable task, and the report shows the rows before and after. No picture: the change alters only the words of rows that the fold shows today, and no layout; the builder read those words from the real view functions (`change_rows`) on disposable records, as text, before and after
2. When Lem later proposes the refused words again and the owner approves them, that new change reads as his, and the earlier refused change still reads as refused, although the two carry the same words.
   1. After the case of criterion 1, Lem changes criterion 2 to "The total shows 0 EUR" again (change 5).
   2. He approves the criteria with it (approval 3).
   3. The row of change 5 says "Approved by you afterwards (approval 3): it is yours, and no cause of not green".
   4. The row of change 3 still says "You said No, and Lem put it back: no cause of not green".
   - no test: as criterion 1; change 3 pairs only with the change back that his No made (`change_answer.backs_of`), so change 5 pairs with nothing whatever its words. No picture: as criterion 1, the change alters only the words of the rows of changes 3 and 5, which the real view functions gave as text on disposable records
3. A change that the owner never refused, made by Lem before an approval of his, still reads "Approved by you afterwards (approval 2): it is yours, and no cause of not green", and in each case of criteria 1, 2 and 3 the pull request lists the same lines and is green or not green just as on main before this change.
   - no test: the row's words are the board's alone and reach no topic, as criterion 1; the pull request's lines and green are in `pr_changes.py` and `green.py`, which the branch does not change and which the import layers keep from reading board code; the builder's report shows them byte for byte the same on the base and the branch. No picture: the row of a change Lem made reads the same words on the base and the branch, and the real view functions gave them as text on disposable records
4. The branch deletes the backlog item of the case it repairs once the checks of criteria 1 to 3 pass, and the two reports the maintainers closed with no code change, and the commit that deletes each one names why it goes.
   - no test: a backlog file reaches no topic; `git ls-files docs/backlog` shows the three files gone

## How it works

The row of a change in the fold says why the change is no cause of not green, in this order:

```mermaid
flowchart TD
  A["A change the pull request does not count"] --> B{"Did his No put it back?"}
  B -->|"yes"| R["You said No, and Lem put it back"]
  B -->|"no"| C{"Did an approval of his come after it?"}
  C -->|"yes"| P["Approved by you afterwards"]
  C -->|"no"| D{"Is it the change back of his No?"}
  D -->|"yes"| S["It puts back the change you said No to"]
  D -->|"no"| E["Confirmed by your Yes, or made by your help on a breaker"]
```

## Rules and their places

- **A change that the write of the owner's No recorded back reads as refused before any other reason, and only the exact pair of `change_answer.backs_of` says so.** Search: `took_of`, `taken_over_by`, `backs_of`, `BACK`, `PUTS_BACK`, "Approved by you afterwards", "Approved by the owner afterwards", `change_rows`. Places: `src/lem/board/views/criteria/approved.py` (`took_of`, its one caller `change_rows`), changed. Read, not changed: `src/lem/model/decisions/changes.py` (`past`, which gives `taken_over_by`), `src/lem/model/asks/change_answer.py` (`backs_of`), `src/lem/app/landing/pr_changes.py` (`who_of`, `lines`: the pull request shows the pair as one line "no change" and gives no approval to it), `src/lem/model/landing/green.py`. Task 1 owns each.

## Tasks

1. **The refused change reads as refused** (criteria 1, 2, 3, 4). In `took_of`, test `change.id in backs` before `taken_over_by`, and keep every other reason and its order; bring its docstring and the module's in line. Check, in a throwaway repository with disposable tasks, the real rows of `change_rows` (the Criteria tab's fold) for the histories of criteria 1, 2 and 3, and a plain approval with no No; compare the pull request's lines and green of each history with main before the change. Remove the probe and the disposable tasks after. Then remove the three backlog items of criterion 4, each named with its reason in the commit: `docs/backlog/after-his-no-and-a-later-approval-of-the-restored-text-the-fold-calls-the.md` (repaired here), `docs/backlog/during-a-wait-for-his-yes-a-missing-criteria-md-compares-the-grilling-with-the.md` and `docs/backlog/lem-s-question-after-the-owner-s-no-can-name-the-criterion-by-its-number-before-an-insert-by-the-lead.md` (retired by the maintainers under the owner's rule to drop cases that need evidence). Files expected: `src/lem/board/views/criteria/approved.py`, the three files of `docs/backlog/`. Tests after: no criterion takes a new test, and the existing tests of the files it changes run after the edit.

## Decisions of the plan

- No new test (decision 3), which the tester's run 2 confirmed on a break of the change that no test on the base catches: the defect is silent, but it reaches no topic of `flow.topics` and no compatibility rule (rule 2 of "The rules of a test"); the ask's check of the real views goes into the report as evidence.
- The overview's warning after a settled change is out of scope (decision 7): 7a18c8307 (PR 471) on main fixed it and removed its backlog item.
- The two retired reports leave with no code change, on the maintainers' check under the owner's rule to drop cases that need evidence.
- The personas' first read flagged only internal words; the criteria take their plainer words with each rule kept, and a second read reads the new text (decision 6).

## What it will not verify

- The board in a browser at phone widths: the change alters only the words of a row that exists today, and no layout.
