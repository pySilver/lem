# Public proof shows only the quote

careful: yes, because the change edits what the pull request and the squash merge commit show of each decision taken in the owner's name ("A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads"), and a defect in the rule that shows a repeated answer once could take a decision's line or its proof off that text (task 1).

## Acceptance criteria

Size: full, because the change has four rules in the pull request and the squash merge commit (the quote alone, one full proof for one answer, the label "The owner's word", and the old plan's criterion), in five places of the code and one plan.

1. For each decision taken in the owner's name, the pull request and the squash merge commit show only the exact words he typed or the option he picked, unchanged, where he gave them and when, and no other text of his message.
   1. At 2026-12-16 18:20 UTC the owner types in a task's session the message `new. Please also check the parking report.`
   2. His sentence "new." answers where the task's shape runs, and Lem keeps it as that decision's proof.
   3. In the pull request and in the merge commit, the line of that decision ends with `The owner's word: the owner typed "new." at 2026-12-16 18:20 UTC`.
   4. The words "parking report" are in neither of them.
   5. An answer that he picks in his Inbox, the window where he answers Lem's questions, shows as `The owner's word: the owner replied "Careful" in the Inbox at 2026-12-17 02:19 UTC`, with no other text of his reply.
2. A merge in the owner's name shows the same short line in the pull request and in the squash merge commit.
   1. At 2026-12-11 10:20 UTC the owner types in the task's session the message `I read the diff. ok, merge it please`.
   2. The session merges with `--typed "ok, merge it please"`.
   3. The pull request and the merge commit say `Merged on the owner's word: the owner typed "ok, merge it please" at 2026-12-11 10:20 UTC`, and the words "I read the diff" are in neither.
   4. A standing word that he typed earlier, for every merge of that session, shows only its quote: `Merged on the owner's word: the owner's standing word, typed at 2026-12-11 22:45 UTC ahead of this merge: "Monitor the board for merges and approve in my name."`, without the sentence "You are in charge now." of the same message.
3. The owner's whole message stays on his machine: Lem's record of the task keeps it beside each quote, and no commit, no pull request and no comment on an issue holds it.
   1. After the merge of criterion 2, Lem's record of the task still holds the message "I read the diff. ok, merge it please".
   2. That record is in the task's folder under `.lem/state/`, which git ignores.
   3. At 2026-12-17 09:12 UTC the owner drops, at the review's stop, a task that came from a GitHub issue, with the message `drop it. Please also check the parking report.`
   4. The comment that Lem posts on the issue and the task's line on Lem's board show `the owner typed "drop it." at 2026-12-17 09:12 UTC`, and the words "parking report" are in neither; Lem's record of the task still holds the whole message.
4. One answer of the owner shows its proof once in each list of decisions, also when it proves several decisions, and each decision keeps its own line.
   1. At 2026-12-17 02:19 UTC the owner picks "Careful" in his Inbox reply.
   2. The session logs two decisions with that reply: "whether the task is careful" and, later, "the careful mark of the task".
   3. In the pull request's fold "Decided with the owner" and in the merge commit, the line of "whether the task is careful" ends with `The owner's word: the owner replied "Careful" in the Inbox at 2026-12-17 02:19 UTC`.
   4. The line of "the careful mark of the task" is still there, with its own choice and reason, and ends with `The owner's word: the same answer as for "whether the task is careful"`.
   5. When one Inbox reply answers two questions, "Careful" for one and "Build" for the other, each answer is its own proof, and the line of each decision shows its own quote.
5. No text that Lem writes for a pull request or a merge commit labels the owner's proof "His word": the label is "The owner's word".
6. The plan of 2026-12-11, `docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, says in its criteria 2 and 5 that a pull request and a merge commit show only the owner's quoted words, where he gave them and when, and that his whole message stays in Lem's record on his own machine, with his word of 2026-12-18 as the reason; and the tests named under those criteria check the new rule.

## How it works

Each list of decisions (the pull request's fold "Decided with the owner", in its body and in its details, and the decisions in the squash commit's body) reads its decisions in their order and remembers each answer of the owner it has shown.

```mermaid
flowchart TD
  A["A decision in the owner's name, with his word"] --> B{"The same answer shown above in this list?"}
  B -->|"no"| C["The line ends with: The owner's word: the quote, the channel and the time"]
  B -->|"yes"| D["The line ends with: The owner's word: the same answer as for the first decision it proved"]
  C --> E["The whole message stays in the task's record on his machine"]
  D --> E
```

## Rules and their places

- **Text that Lem writes for the forge (a pull request, a squash commit) shows the owner's word as its short line: the quote, the channel and the time, never his whole message.** Search: `.line()`, `proof`, `OwnerWord`, `message`, `His word`, in `src/lem`, and one layer up (the callers of `pr_decisions.after`, `merge_decided.line`, `merge_decided.owner_line`). Places:
  - `src/lem/records/owner_word.py` `OwnerWord.line` (the short line) and a second method for the local line with the whole message (task 1);
  - `src/lem/app/landing/pr_decisions.py` `after` (task 1);
  - `src/lem/model/landing/merge_decided.py` `line` and `owner_line` (task 1), read by `merge_call` (the squash body) and `merge_notes` (the pull request after the merge);
  - `src/lem/model/task/again_task.py` `decided`: its `why` holds today the line with the whole message, and the pull request prints the `why` (task 1).
- **A local text keeps the whole message.** Places: `src/lem/model/task/learned.py` `stopped` (the file `learned.md` of the task directory) (task 1).
- **A drop at the review's stop writes the short line into the task's journal, and keeps the whole message in the landing's record.** The journal's newest state line goes to the board and, for a task from a GitHub issue, into the comment `lem issue drop` posts (`src/lem/app/tasks/issues/words.py` `dropped` and `first_line`), so it is public. Places: `src/lem/app/landing/stop_answer.py` `drop_line` (the short line) and `dropped`, which also writes a `StopAnswer` with the answer `drop` and the proof into `Landing.answers` (a word and a key the record has today, `records/landing/record.py`), so the whole message stays in the record; the builder checks each reader of `Landing.answers` (`review_due`, `review_run`, `stop_merged`) against an answer `drop` (task 1).
- **One answer shows its proof once in one list.** Places: `src/lem/app/landing/pr_folds.py` `blocks` (the fold of the owner's decisions, for `lined` and for `told`), `src/lem/model/landing/merge_decided.py` `block`, `src/lem/app/landing/explainer_given.py` `his_lines` (the decisions the owner took, on the merge page that the pull request links) (task 1).

## Tasks

1. The short line, the local line, the label "The owner's word", and one answer once in a list. Serves 1, 2, 3, 4, 5. Files: `src/lem/records/owner_word.py`, `src/lem/app/landing/pr_decisions.py`, `src/lem/app/landing/pr_folds.py`, `src/lem/model/landing/merge_decided.py`, `src/lem/model/task/again_task.py`, `src/lem/model/task/learned.py`, `src/lem/app/landing/stop_answer.py`, `src/lem/app/landing/explainer_given.py`, and their tests. The two tests of the old plan's criteria 2 and 5 in `tests/unit/landing/test_owner_word_proof.py` (`test_criterion_2_a_whole_sentence_he_typed_after_the_proposal_merges_and_shows`, `test_criterion_5_his_standing_word_in_a_session_of_no_task_merges_and_shows`) assert the whole message in public today, through the helper `shown`: the tester turns them to the new rule. Tests first: the tests of criteria 1, 2 and 4 assert the absent sentence and the back reference before the code exists, and a red test names the exact line to make. The record's form does not change: `OwnerWord` keeps every key, so the two-release rule is not reached.
2. Criterion 2 and criterion 5 of `docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, with the story of a standing word in its criterion 5, step 3, say the new rule, with one line that names the owner's word of 2026-12-18 and this plan. The writer takes it. Serves 6.

## Decisions

- **"The same answer" is the same record of the owner's word.** Two proofs are one answer when their records are equal: the same channel, quote, message, moment, session, thread and reply. Two picks of one Inbox reply have two quotes, so they are two answers. Rests on: the ask's case, commit 55d802589, where one reply's text repeated four times.
- **A repeated answer keeps its decision's line.** Only the proof part becomes `the same answer as for "WHAT"`, with the `what` of the first decision in that list that it proved; the decision, its choice and its reason stay, so no decision leaves the pull request. The name of the first decision, and not "above", tells a reader of the merge commit which line to read (the personas' read of the dropped task's criteria, 2026-12-18).
- **The start again's decision gets a short reason.** Its `why` is `the owner's word to start it again`, since its proof line shows the quote: today the `why` repeats the line with the whole message.
- **A wrong quote is no longer plain to see in public.** The 2026-12-11 plan showed the whole message beside the quote so that a quote taken against its meaning was plain to see. The owner chose on 2026-12-18 to keep the message local; the check that a quote is one whole sentence of his message stays, and the local record keeps the message for a check.
- **The stage files and the rulings keep their words.** The owner's answer of 2026-12-18 limits the new label to text that Lem's code writes; a `--why` that a stage file gives a session ("his answer to the line of the open") is outside this task.
- **Old commits and old records stay as they are.** A record of an older release still reads, since no key changes.
- **The owner's words of a decision stay as the session gives them.** `--words` of `lem decisions log` shows in the pull request as `The owner's words: "..."` (`pr_decisions.after`); it is the session's copy of his answer, which the stage files name, and no proof of his word. The task does not cut it: the review reads the pull request text of this task for a whole message in that place.
- **No example in this task's files quotes the owner's real message.** The message of each case is invented (`new. Please also check the parking report.`); the pasted prompt of commit 55d802589 goes into no file, test, fixture or text of the branch, and a grep of `git log -p main..HEAD` for its words runs before each push.
- **No ruling bullet.** No bullet of `docs/rulings/rulings.md` states the old rule; the ask names only the old plan's criterion as the place of the rule.

## What it will not verify

- The text of merges and pull requests made before this change: the ask leaves them as they are.
- An answer on Lem's page in a decision's line: no command writes such a proof on a decision today (`records/owner_word.py`), so criterion 1 names the typed and the Inbox channels only; the short line of a page answer changes the same way.
- The Linear tracker's "drop", where an agent writes the reason in one line from the task's state: no code of Lem's writes that line, so the review reads the text of that skill only.
