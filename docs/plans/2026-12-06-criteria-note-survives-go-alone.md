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

1. **The word keeps his note on the criteria.** Serves criteria 1, 2 and 3. When the take of his replies before "go alone" or before the sweep of "busy" reads a note of his on the criteria's ask (`criteria_rule.reading` gives `note`), the word's write leaves that ask open, as it leaves open a question that his own words answer (`held`), and takes no pick for it. The word's result says so in one line (`criteria` in the result of `lem task alone`, and in each task's result of `lem owner busy`, both `alone_one.Went`), with the id of each reply that carries the note: "the owner's note on the criteria waits for the session: lem ask took SLUG --inbox REPLY gives his words". `CriteriaTook.say` is not that line: it names the note as "HIS NOTE", and his words are only in `Took.notes`. `lem ask show SLUG` lists his reply until the session records what the note means, since the ask still waits (`late_listed.owed`), and `lem ask took SLUG --inbox REPLY` after the word gives his words in `notes` with the rule's line, as it does today for an ask that waits. So the session that typed the word, where `alone_acts.woken` wakes nobody, and a session that a word from outside woke both read his words by the same two commands. The approval without him closes what the word left open: `lem criteria approve SLUG --file FILE --alone` withdraws, in the same write, each criteria's ask that still waits, with "No longer asked: the criteria were approved without you" and its withdrawal in the Inbox due, and runs that withdrawal after the write as `answer_asks.ran` runs one, refused with the approval on record when it fails and left due. Today that approval ends the criteria's wait but leaves its ask open (`app/criteria/approve.py` `make` touches no ask), so after a note the session keeps as a direction, or one on the fast track, the old question would wait in his Inbox and `late_listed.owed` would list his reply for ever. A note that is his No closes the ask earlier, through `lem criteria change --typed` (`answer_asks.with_asks`). With no note on the criteria, the word does with the criteria's ask what it does today: it withdraws it, but the sweep of "busy" keeps the criteria's ask of a request somebody else wrote for his yes (`criteria_his`, which `alone_word.went` passes as `criteria_stays`), with a note or without one; such an ask is not this task's change. Tests: the case of criterion 1 through `lem task alone`, whose result's `criteria` line names his reply, and whose `lem ask took SLUG --inbox REPLY` after the word gives "Exclude archived rows" in `notes`; the same case through the sweep of "busy" for his own request (`criteria_his` false); and, for criterion 3, the session's `lem criteria change SLUG --typed --words "Exclude archived rows" --question Q --source inbox` after the word, which leaves no criteria's question open in the record; and the direction "Use tomlkit" with no pick, after "go alone": the session's `lem criteria approve --alone` leaves no criteria's ask that waits, the Inbox fake got its withdrawal, and `lem ask show SLUG` lists his reply no more. Expected files: `src/lem/app/tasks/alone_acts.py`, `src/lem/app/tasks/alone_one.py`, `src/lem/model/asks/alone_picks.py` and their docstrings, `src/lem/app/asks/late_listed.py` when the listing needs it, `src/lem/app/criteria/approve.py` and `src/lem/model/criteria/approve.py` with the withdrawal of the criteria's asks, and tests beside `tests/unit/owner/test_go_alone.py` and `tests/unit/owner/test_busy.py`.
2. **The stage text says where the session finds his note.** Serves criterion 1. `skills/lem/stages/correct.md`, the part on "go alone" and the part on "busy": a result with a `criteria` line, in the session that said the word, means that his note on the criteria waits, and the session takes each reply the line names with `lem ask took SLUG --inbox REPLY`, whose `notes` hold his words; a session that `lem: SLUG owner` woke runs `lem ask show SLUG` and takes each reply it lists the same way before it goes on. `skills/lem/prompts/session.md`, the `owner` wake, says the same in one clause. The docstrings of task 1 that say the criteria's ask is always withdrawn are task 1's.

## Decisions

- The note stays with the criteria's ask that is open, and gets no new field in the task's record: the record keeps its form, so the two-release rule of `AGENTS.md` does not apply, and the session takes the note with the commands that take it today (`lem ask took`, `lem criteria change --typed`, `lem criteria approve --shown`). It rests on `took_inbox.criteria_of`, which reads the criteria's ask only while it waits, and on `late_listed.owed`, which lists a reply only for an ask that waits.
- The withdrawal of a criteria's ask that waits at `--alone` (question 4 of the plan talk) sits on the first decision, which keeps the ask open, and that rests on criterion 1, step 4 ("The criteria's question stays open"). It prevents the old question that waits in his Inbox after an approval without him; the input is a note the session keeps as a direction, or a note on the fast track, where `--typed` is refused; without it, criterion 3 fails for those notes. It reaches every `--alone` approval with a criteria's ask that waits; before this change none had one in a task of the day, since the word withdrew it.
- A note he sends after "go alone", to a criteria's question that the word withdrew, is left out of this task: the ask names his note sent before the word, and his Inbox shows the withdrawn question as "No longer asked".

## What it will not verify

- A live reply in the Plannotator Inbox: the tests use the Inbox port's fake, as the tests of "go alone" do.
