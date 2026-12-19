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
  B -->|"yes"| F{"Does another line of this list, with a different proof, have the first decision's name?"}
  F -->|"yes"| C
  F -->|"no"| D["The line ends with: The owner's word: the same answer as for the first decision it proved"]
  C --> E["The whole message stays in the task's record on his machine"]
  D --> E
```

## Rules and their places

- **Text that Lem writes for the forge (a pull request, a squash commit) shows the owner's word as its short line: the quote, the channel and the time, never his whole message.** Search: `.line()`, `proof`, `OwnerWord`, `message`, `His word`, in `src/lem`, and one layer up (the callers of `pr_decisions.after`, `merge_decided.line`, `merge_decided.owner_line`). Places:
  - `src/lem/records/owner_word.py` `OwnerWord.line` (the short line) and a second method for the local line with the whole message (task 1);
  - `src/lem/app/landing/pr_decisions.py` `after` (task 1);
  - `src/lem/model/landing/merge_decided.py` `line` and `owner_line` (task 1), read by `merge_call` (the squash body) and `merge_notes` (the pull request after the merge);
  - `src/lem/model/task/again_task.py` `decided`: its `why` holds today the line with the whole message, and the pull request prints the `why` (task 1);
  - `src/lem/app/landing/pr_decisions.py` `after` and `src/lem/model/landing/merge_decided.py` `line` again, for a `why` stored by an older release: a `why` that holds its proof's local line shows with the short line in that place (`why.replace(proof.local_line(), proof.line())`), so a start again that Lem 0.4.35 recorded and that is proposed after the update publishes no whole message. The local line keeps the text of today's `OwnerWord.line` byte for byte, so the replace finds it; only `again_task.decided` stores such a `why` (a search of `why=` in `src/lem`) (task 1, question 4 of the talk);
  - `src/lem/app/landing/pr_reviews.py` `quoted`, the round that read the owner's repair at the merge, which `pr_results.review_line` and `pr_text.body` publish: for a typed proof it shows the proof's quote, the one sentence Lem checked, and for a reply it shows `OwnerRepair.what` as today, which `word_reply.words_of` limits to his note on the Repair answer. `OwnerRepair.what` keeps his whole typed message (`app/owner/word.py` `heard_words`), which the builder of the repair reads (`app/landing/owner_repair.py`); it stays in the local record and in the local state lines of `model/landing/owner_repair.py` (task 1, question 2 of the talk).
- **A local text keeps the whole message.** Places: `src/lem/model/task/learned.py` `stopped` (the file `learned.md` of the task directory) (task 1).
- **A drop at the review's stop writes the short line into the task's journal, and keeps the whole message in the landing's record.** The journal's newest state line goes to the board and, for a task from a GitHub issue, into the comment `lem issue drop` posts (`src/lem/app/tasks/issues/words.py` `dropped` and `first_line`), so it is public. Places: `src/lem/app/landing/stop_answer.py` `drop_line` (the short line) and `dropped`, which also writes a `StopAnswer` with the answer `drop` and the proof into `Landing.answers` (a word and a key the record has today, `records/landing/record.py`), so the whole message stays in the record; the builder checks each reader of `Landing.answers` (`review_due`, `review_run`, `stop_merged`, `app/landing/stop_files.py` `said`, `stop_answer.repaired`) against an answer `drop` (task 1). The answer goes into the record in the same write as the drop: `src/lem/app/tasks/drop.py` `locked` takes the `StopAnswer` and adds it to `Landing.answers` inside its one `tasks.update`, beside the move to `dropped`, and `src/lem/app/tasks/drop_feature.py` `locked` passes it through to it. A drop that `drop.merged_refusal` or a refused part stops writes no answer, and no write after the drop can be lost (task 1, question 3 of the talk).
- **One answer shows its proof once in one list.** Places: `src/lem/app/landing/pr_folds.py` `blocks` (the fold of the owner's decisions, for `lined` and for `told`), `src/lem/model/landing/merge_decided.py` `block`, `src/lem/app/landing/explainer_given.py` `his_lines` (the decisions the owner took, on the merge page that the pull request links), `src/lem/addons/inbox/alone_plan.py` `others` (the decisions of a task that went alone, his own too, in the plan's message in his Inbox) (task 1). Search: the callers of `pr_decisions.line_of` and `taken_lines` in `src/lem`; `explainer_held.left_out`, `merge_picks.lines` and `merge_fold.lines` list only decisions taken for him, which carry no proof, and stay as they are (question 8 of the talk).
- **The label of the owner's proof in text that Lem writes for the forge is "The owner's word", never "His word".** Search: `His word`, `his word`, `Merged on`, in the strings of `src/lem`. Places: `src/lem/app/landing/pr_decisions.py` `after` and `src/lem/model/landing/merge_decided.py` `line`, which each write the label beside the proof line; `merge_decided.owner_line` says "on the owner's word" already (task 1, question 10 of the talk).

## Tasks

1. The short line, the local line, the label "The owner's word", and one answer once in a list. Serves 1, 2, 3, 4, 5. Files: `src/lem/records/owner_word.py`, `src/lem/app/landing/pr_decisions.py`, `src/lem/app/landing/pr_folds.py`, `src/lem/model/landing/merge_decided.py`, `src/lem/model/task/again_task.py`, `src/lem/model/task/learned.py`, `src/lem/app/landing/stop_answer.py`, `src/lem/app/landing/explainer_given.py`, `src/lem/app/landing/pr_reviews.py`, `src/lem/app/tasks/drop.py`, `src/lem/app/tasks/drop_feature.py`, `src/lem/addons/inbox/alone_plan.py`, and their tests. `test_criterion_7_his_typed_words_after_the_stop_end_it_and_stay_with_the_decision` in `tests/unit/owner/test_owner_word_decisions_proof.py` asserts the whole message in `merge_decided.block` today: the tester turns it to the new rule too, and keeps its check that the record holds the message (question 9 of the talk). The two tests of the old plan's criteria 2 and 5 in `tests/unit/landing/test_owner_word_proof.py` (`test_criterion_2_a_whole_sentence_he_typed_after_the_proposal_merges_and_shows`, `test_criterion_5_his_standing_word_in_a_session_of_no_task_merges_and_shows`) assert the whole message in public today, through the helper `shown`: the tester turns them to the new rule. Tests first: the tests of criteria 1, 2 and 4 assert the absent sentence and the back reference before the code exists, and a red test names the exact line to make. The record's form does not change: `OwnerWord` keeps every key, so the two-release rule is not reached.
2. Criterion 2 and criterion 5 of `docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, with the story of a standing word in its criterion 5, step 3, say the new rule, with one line that names the owner's word of 2026-12-18 and this plan. The writer takes it. Serves 6.

## Decisions

- **"The same answer" is the same record of the owner's word.** Two proofs are one answer when their records are equal: the same channel, quote, message, moment, session, thread and reply. Two picks of one Inbox reply have two quotes, so they are two answers. Two picks of the same label in one reply, "Yes" for two questions, are one record: a decision's proof keeps no question (`app/owner/asked_reply.py` `put_of` reads every block of the message, and `word_reply.word_of` keeps the quote, the message, the thread and the reply), so Lem cannot tell them apart, and the second line shows the back reference. That reference leads to a line with the same quote, channel and time, so no fact of his word is lost or wrong in the text; a key of the question would change the record's form for a case whose text would read the same (question 6 of the talk). Rests on: the ask's case, commit 55d802589, where one reply's text repeated four times.
- **A repeated answer keeps its decision's line.** Only the proof part becomes `the same answer as for "WHAT"`, with the `what` of the first decision in that list that it proved; the decision, its choice and its reason stay, so no decision leaves the pull request. The name of the first decision, and not "above", tells a reader of the merge commit which line to read (the personas' read of the dropped task's criteria, 2026-12-18). The name tells one line only when it is unique: `lem decisions log` keeps any `what` (`model/decisions/log.py` `taken_of`), and "who merges the task" comes more than once (`model/decisions/marks.py`). So a repeat shows its full short line, and no back reference, when another line of the same list with a different proof has the first decision's `what`; two same-named lines with one proof keep the back reference, so the proof shows once (question 7 of the talk; decision 10, the gate's pick).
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

## Plan talk

Who argued the plan:

- Reviewer: Codex, seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`; its pane's status line showed `GPT 6.3 Astra high`. Another family than the defender's.
- Defender: Claude Code; its pane's status line showed `Opus 5.5 high`.

The reviewer's say-back agreed with the criteria and with the code, so the list has no question 1. Six turns (`talk-turns.md` in the task directory).

The list, as the reviewer gave it:

2. **The repair at the merge publishes the whole message** (`app/landing/pr_reviews.py` `quoted`, from `app/owner/word.py` `heard_words`). Repaired in 0cc3bc207: for a typed proof the round's line shows the proof's quote, and `OwnerRepair.what` stays local for the builder; the reviewer closed the typed half at the cause. It held twice on the reply half: the note on a Repair answer, which `word_reply.words_of` gives whole, still goes public. A design choice. Positions: the plan shows the note, his answer on that one question, as the 2026-12-14 plan's criterion 6 shows it ("Round 3 read the owner's repair at the merge (commit e4f5a6b), 'the map shows two copies of the legend'"), while criterion 1, step 5 excludes only other text of his reply; the reviewer shows the checked pick alone, since criterion 3 keeps his whole message off the pull request, also when the note is the whole reply body. Step 5 of `stages/plan.md` takes it.
3. **The drop's proof needs the drop's own write** (`app/tasks/drop.py` `locked`, `app/tasks/drop_feature.py` `locked`). Repaired in 0cc3bc207: `drop.locked` adds the `StopAnswer` inside its one `tasks.update`. Closed, at the cause. Settled by the two, not checked by the review.
4. **Records of 0.4.35 still publish the whole message after the update** (an old start again's `why`; an old drop's journal line, which a later session's `lem issue drop` posts from `issues/words.py` `dropped`). Repaired in 0cc3bc207 with `why.replace(proof.local_line(), proof.line())`, a layer over the decision "Old commits and old records stay as they are" (the ask: "Old commits stay as they are"); the drop half was refuted with `stages/correct.md`:146. Held: the replace shows the short proof twice in one line, against criterion 4, and any later session posts an owed drop (`stages/land.md` 47-49, `lem-github/SKILL.md` 100-104). No refutation stood. A design choice. Positions: a layer for records 0.4.35 wrote, against no layer, as the ask leaves old things. Step 5 takes it.
5. **The owner's own decision logged after the proposal never reaches the pull request** (`app/decisions/said_after.py` `said` edits at once only for a decision taken for him; `app/landing/merge_fold.py` `lines` takes `pr_decisions.taken_for`; `merge_notes.body_of` adds only the line of `autonomous.reviews`). Refuted: the change alters the text of each line Lem prints, not which lines it prints, and the gap is today's. Held: criterion 1 opens "For each decision taken in the owner's name". No repair: the edit at once and the fold placement are built for decisions taken for him. Open, a scope question and what a person sees. Positions: out of this change, against adding his later decisions to the pull request. Step 5 takes it.
6. **Two picks of one label in one reply are one record** (`app/owner/asked_reply.py` `put_of`, `word_reply.word_of`). Repaired in 0cc3bc207 as a stated limit in the decision "The same answer". Closed. Settled by the two, not checked by the review.
7. **A back reference by a name that repeats** (`model/decisions/log.py` `taken_of`, `model/decisions/marks.py`). Repaired in 0cc3bc207: a repeat shows its full line when the first decision's name is on another line of the list; the decision "A repeated answer keeps its decision's line" changed. Held: the test counts the repeat's own line, so two same-named decisions with one proof print the proof twice, against criterion 4. No refutation stood. A design choice. Positions: the back reference by name with that fallback, against a reference a reader can place when names repeat. Step 5 takes it.
8. **The Inbox plan's list repeats a proof** (`addons/inbox/alone_plan.py` `others`). Repaired in 0cc3bc207. Closed. Settled by the two, not checked by the review.
9. **Another test asserts the whole message in public** (`tests/unit/owner/test_owner_word_decisions_proof.py` `test_criterion_7_...`). Repaired in 0cc3bc207, named in task 1. Closed. Settled by the two, not checked by the review.
10. **The label rule is not in `## Rules and their places`**. Repaired in 0cc3bc207 with its places `pr_decisions.after` and `merge_decided.line`. Closed. Settled by the two, not checked by the review.

Mechanisms the repairs added: the write of the drop's answer inside `drop.locked`'s update (question 3), at the cause, on the decision to keep the whole message of a drop in `Landing.answers` (criterion 3, step 4); the replace of an old `why` (question 4), a layer over "Old commits and old records stay as they are", which held.

Raised, not argued (by the defender, after the first turn): criterion 2, step 4 wants the standing line `the owner's standing word, typed at TIME ahead of this merge: "QUOTE"`, and `OwnerWord.line` says today `typed at TIME in a session that holds no task`; the places of rule 1 do not name the new words (`records/owner_word.py` `OwnerWord.line`, its standing branch).

Refused additions: none.

What changed, by task: task 1 takes `app/landing/pr_reviews.py` (2), `app/tasks/drop.py` and `app/tasks/drop_feature.py` (3), the old `why` in `pr_decisions.after` and `merge_decided.line` (4), `addons/inbox/alone_plan.py` (8) and the test of question 9; `## Rules and their places` gained the label rule (10) and the places above; the decisions "The same answer" (6) and "A repeated answer keeps its decision's line" (7) and the chart of "How it works" (7) changed. Task 2 did not change.
