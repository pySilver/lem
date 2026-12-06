# His note on the criteria survives "go alone" and "busy"

careful: yes, because the change reaches two topics of the owner's: "A task's record is lost or wrong: its state, its decisions and its approved criteria", since his No and his note decide the criteria the task builds; and "A decision that is the owner's is taken without him", since today the task builds the old criteria after his No.

## Acceptance criteria

Size: full, because the repair changes what two words of the owner's, "go alone" and "busy", do with his answer to the criteria, which two careful topics reach.

1. His note on the criteria, sent in his Inbox before he says "go alone", reaches the task's session, and the task goes on alone with the criteria that his note asks for.
   1. The criteria of export-notes say that the export takes every row.
   2. In his Inbox he answers the criteria's question: No, with the note "Exclude archived rows".
   3. Then he sends "go alone".
   4. The criteria's question stays open, and the task's session gets his note to read.
   5. The session reads the note as his No, and the criteria change to "the export leaves out archived rows".
   6. The task goes on alone with the changed criteria.
2. His "busy" in place of "go alone" ends the same way: in the case of criterion 1, with "busy" at step 3, the task goes on alone with the criteria that leave out archived rows.
3. When the session records what his note means, no question about the old criteria waits for him in his Inbox: after step 5 of criterion 1, the old criteria's question in the thread of export-notes is closed.

## How it works

The word takes his Inbox replies first, then makes its one write. The change is in the branch of a note on the criteria.

```mermaid
flowchart TD
  A["He says go alone or busy"] --> B["Lem takes his Inbox replies to the task"]
  B --> C{"A note of his on the criteria"}
  C -->|"no"| D["The criteria's question goes as today: withdrawn, but kept for his yes under busy when somebody else wrote the request"]
  C -->|"yes"| E["The criteria's question stays open"]
  E --> F["The session reads his note"]
  F --> G["The criteria change, or his direction is kept"]
  G --> H["The old criteria's question closes"]
  H --> I["The task goes on alone"]
  D --> I
```

## Tasks

1. **The word keeps his note on the criteria.** Serves criteria 1, 2 and 3. When the take of his replies before "go alone" or before the sweep of "busy" reads a note of his on the criteria's ask (`criteria_rule.reading` gives `note`), the word's write leaves that ask open, as it leaves open a question that his own words answer (`held`), and takes no pick for it. The word's result says so in one line (`criteria` in the result of `lem task alone`, and in each task's result of `lem owner busy`, both `alone_one.Went`), with the id of each reply that carries the note: "the owner's note on the criteria waits for the session: lem ask took SLUG --inbox REPLY gives his words". `CriteriaTook.say` is not that line: it names the note as "HIS NOTE", and his words are only in `Took.notes`. `lem ask show SLUG` lists his reply until the session records what the note means, since the ask still waits (`late_listed.owed`), and `lem ask took SLUG --inbox REPLY` after the word gives his words in `notes` with the rule's line, as it does today for an ask that waits. So the session that typed the word, where `alone_acts.woken` wakes nobody, and a session that a word from outside woke both read his words by the same two commands. The approval without him closes what the word left open: `lem criteria approve SLUG --file FILE --alone` withdraws, in the same write, each criteria's ask that still waits, with "No longer asked: the criteria were approved without you" and its withdrawal in the Inbox due, and runs that withdrawal after the write as `answer_asks.ran` runs one, refused with the approval on record when it fails and left due. Today that approval ends the criteria's wait but leaves its ask open (`app/criteria/approve.py` `make` touches no ask), so after a note the session keeps as a direction, or one on the fast track, the old question would wait in his Inbox and `late_listed.owed` would list his reply for ever. A note that is his No closes the ask earlier, through `lem criteria change --typed` (`answer_asks.with_asks`). The same "busy" heard again counts no criteria's ask: `owed.taken_by_sweep` takes an ask only when it waits and is not the criteria's, so `busy_task.one_owed` reads no Inbox for an ask the first sweep left open for his note, at each look of the joined machines, while the session has not taken it. In a task that goes alone by "busy", a criteria's ask that waits is either the one of a request somebody else wrote, which the sweep keeps for his yes and `taken_by_sweep` skips today, or one the first sweep left open for his note: no new criteria's ask is put while the task goes alone (`criteria_put.asked_of_him`), and the first sweep of a "busy" is `busy_task.sweeping`, never `one_owed`. With no note on the criteria, the word does with the criteria's ask what it does today: it withdraws it, but the sweep of "busy" keeps the criteria's ask of a request somebody else wrote for his yes (`criteria_his`, which `alone_word.went` passes as `criteria_stays`), with a note or without one; such an ask is not this task's change. Tests: the case of criterion 1 through `lem task alone`, whose result's `criteria` line names his reply, and whose `lem ask took SLUG --inbox REPLY` after the word gives "Exclude archived rows" in `notes`; the same case through the sweep of "busy" for his own request (`criteria_his` false); and, for criteria 1 and 3, the session's whole path after the word, as task 2 writes it: `lem criteria change SLUG --typed --words "Exclude archived rows" --question Q --source inbox`, then `lem criteria change SLUG --file FILE --words "Exclude archived rows"` with the export's criterion that leaves out archived rows, then the personas' read recorded on that text, then `lem criteria approve SLUG --file FILE --alone`; the test finds the new approval's criterion text that leaves out archived rows, no criteria's question open in the record, and the withdrawal of the old question in the Inbox fake. A record check after the No alone is not the test: `approvers.no_on_record` lets `--alone` approve the old text in a task of the day, by the ruling of "go alone" (`alone_approval.py`, "Nothing refuses it because he ... said No"), so only the path's end shows the change; and the direction "Use tomlkit" with no pick, after "go alone": the session's `lem criteria approve --alone` leaves no criteria's ask that waits, the Inbox fake got its withdrawal, and `lem ask show SLUG` lists his reply no more; and a fast-track task of a ticket somebody else wrote, whose one criterion's ask gets No with "Exclude archived rows", then "go alone": the word leaves the ask open, and after the changed `criteria.md`, its read and `--alone`, the approval holds the changed criterion and the old question is withdrawn; and the same "busy" heard again on a task of his own request whose one ask that waits is the criteria's ask the first sweep left open: `busy_task.one_owed` gives None, and the Inbox fake has no read. Expected files: `src/lem/app/tasks/alone_acts.py`, `src/lem/app/tasks/alone_one.py`, `src/lem/model/asks/alone_picks.py` and their docstrings, `src/lem/app/asks/late_listed.py` when the listing needs it, `src/lem/app/criteria/approve.py` and `src/lem/model/criteria/approve.py` with the withdrawal of the criteria's asks, `src/lem/model/owner/owed.py`, and tests beside `tests/unit/owner/test_go_alone.py` and `tests/unit/owner/test_busy.py`.
2. **The stage text says where the session finds his note.** Serves criterion 1. `skills/lem/stages/correct.md`, the part on "go alone" and the part on "busy": a result with a `criteria` line, in the session that said the word, means that his note on the criteria waits, and the session takes each reply the line names with `lem ask took SLUG --inbox REPLY`, whose `notes` hold his words; a session that `lem: SLUG owner` woke runs `lem ask show SLUG` and takes each reply it lists the same way before it goes on. `skills/lem/prompts/session.md`, the `owner` wake, says the same in one clause. `skills/lem/stages/interview.md`, "Without him", gets one step before its step 2: his note on the criteria from before his word is read by the rule of step 6. A note that names a criterion or the set's scope is his No: step 6's parts 1 to 3 (`--typed`, the new text in `criteria-change.md`, `lem criteria change --file`), and not its part 4, since `lem ask put` refuses the criteria's ask in a task that goes alone (`criteria_put.asked_of_him`); the read of step 3 then runs on the new text, and step 5's `--alone` approves it. A note that only gives a direction goes into `directions.md`, and with his No `lem criteria change --unchanged` runs; then steps 3 and 5. The approval without him never comes before the session took his note. On the fast track (a ticket or an item somebody else wrote, whose one criterion waits for his yes), the step says the fast track's own way: `lem criteria change` refuses that track (`model/criteria/change.py` `changeable`, `fast-track`), so his words go into `criteria.md` as `stages/new.md`, "The fast track", step 1, says, with no `--typed` and no new ask; then the personas' read of the changed criterion and `--alone` (`alone_approval.in_his_name` names that path), whose withdrawal of the criteria's ask that waits (task 1) closes the old question. `skills/lem/stages/new.md`, "The fast track", step 1, says in one clause that a task that goes alone takes his note by that step of "Without him". The docstrings of task 1 that say the criteria's ask is always withdrawn are task 1's.

## Decisions

- The note stays with the criteria's ask that is open, and gets no new field in the task's record: the record keeps its form, so the two-release rule of `AGENTS.md` does not apply, and the session takes the note with the commands that take it today (`lem ask took`, `lem criteria change --typed`, `lem criteria approve --shown`). It rests on `took_inbox.criteria_of`, which reads the criteria's ask only while it waits, and on `late_listed.owed`, which lists a reply only for an ask that waits.
- The withdrawal of a criteria's ask that waits at `--alone` (question 4 of the plan talk) sits on the first decision, which keeps the ask open, and that rests on criterion 1, step 4 ("The criteria's question stays open"). It prevents the old question that waits in his Inbox after an approval without him; the input is a note the session keeps as a direction, or a note on the fast track, where `--typed` is refused; without it, criterion 3 fails for those notes. It reaches every `--alone` approval with a criteria's ask that waits; before this change none had one in a task of the day, since the word withdrew it.
- A note he sends after "go alone", to a criteria's question that the word withdrew, is left out of this task: the ask names his note sent before the word, and his Inbox shows the withdrawn question as "No longer asked".

## What it will not verify

- A live reply in the Plannotator Inbox: the tests use the Inbox port's fake, as the tests of "go alone" do.

## Plan talk

Who argued the plan:

- The reviewer: codex, GPT 6.2 Sol, effort high (its pane's status line), the seat `codex/gpt-6.2-sol:high` of `.lem/settings.toml`. Another model family than the defender. It sat alone; no stand-in.
- The defender: claude, Opus 5.5, effort high (its pane's status line).

The talk had 6 turns for 6 questions (the bound is 26).

The reviewer's list, and how each question ended:

1. **What makes the session change the text before it approves the criteria alone, and which check proves it?** Settled. Repaired in 5604e7f4b: task 2 gives "Without him" in `stages/interview.md` the path from his note (step 6, parts 1 to 3, then the read and `--alone`), and task 1's test runs that path to the approval. The reviewer held it once: a session that stops after `--typed` takes "His No on record". The refutation closed it: `prompts/session.md`, "His No on record", runs the change with his note first, and `alone_approval.asked_of_him` refuses the new ask with the read and `--alone` as its fix (`alone_approval.READ`). Settled by the two, not checked by the review.
2. **How does the session that said the word get his words?** Settled. Repaired in dde8ada70: the word's result has a `criteria` line that names each reply with his note, and `lem ask took SLUG --inbox REPLY` gives his words in `notes` (`criteria_read.answer_of`, `criteria_took.took`). Settled by the two, not checked by the review.
3. **Which path takes a note on the fast track, where `--typed` is refused?** Settled. Repaired in e8769fd47: his words go into `criteria.md` as `stages/new.md`, "The fast track", step 1, says, then the read and `--alone`; the withdrawal of question 4 closes the old question. Settled by the two, not checked by the review.
4. **Which step closes the old question after the session keeps a direction?** Settled. Repaired in 32dc42e6d: `lem criteria approve --alone` withdraws each criteria's ask that still waits. Settled by the two, not checked by the review.
5. **Does the same "busy" heard again read the Inbox at each look while a note waits?** A design choice, open. Repaired in 098ce55c0 (`owed.taken_by_sweep` counts no criteria's ask). The reviewer held it: when the first sweep's Inbox read fails (`busy_task.one_swept` turns the refusal into a line, after `busy.busied` wrote the word), a criteria's ask with no note stays open, and the new predicate makes the owed sweep of `busy_take.taken` skip it, against criterion 2 of `docs/plans/2026-12-05-go-alone-review-fixes.md`. The defender had no refutation. The two positions: the plan as it stands, a skip of every criteria's ask in the owed sweep (cite: `criteria_put.asked_of_him`, no criteria's ask is put while the task goes alone); against the reversed repair, the owed sweep as today, which takes the criteria's ask again after a failed first sweep and reads the Inbox at each look while a note waits for the session (cite: `busy_take.taken`, criterion 2 of the plan of 2026-12-05). `stages/plan.md`, step 5, takes it up the ladder; its decision is below.
6. **Does the no-note branch keep the exception of a request somebody else wrote?** Settled. Repaired in 722779364: the chart and task 1 say that the busy sweep keeps that ask for his yes, as today. Settled by the two, not checked by the review.

Each mechanism a repair added:

- The withdrawal of a criteria's ask that waits at `--alone` (question 4): a layer over decision 1, which the reviewer accepted with its cite, criterion 1, step 4.
- The skip of every criteria's ask in the owed sweep of "busy" (question 5): a layer over decision 1, open as a design choice.

Raised, not argued:

- A direction with an explicit Yes counts as his approval (`skills/lem/harness/claude-code/ask-owner.md`, "The criteria"), but task 2's step sends a direction through the approval without him. Mechanism: the new "Without him" step; place: task 2.

Refused as unpriced: none.

What changed in the plan: task 1 keeps the note's ask open, puts a `criteria` line in the word's result (2), withdraws a waiting criteria's ask at `--alone` (4), counts no criteria's ask in the owed sweep (5), keeps the exception of `criteria_his` (6), and tests the whole path to the approval, the fast track, the direction and the owed sweep (1, 3, 4, 5). Task 2 adds the step of "Without him" in `stages/interview.md` (1), the fast track's way and a clause in `stages/new.md` (3), and the result's line in `stages/correct.md` (2). Decisions gained the price of the mechanism of question 4.
