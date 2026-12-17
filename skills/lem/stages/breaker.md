# The circuit breaker

Read by a lead, or a plan talk's defender, when the breaker trips, and at no other time. The build
asks the owner nothing: the ladder decides every choice (`stages/ladder.md`), its pick is taken, and
he reads it at the pull request. "I'd rather review the PR and request a fix then find a work
blocked on some question that automated anwers could answer right" (the owner, 2026-11-20). Only
the breaker stops a task, and only that task: the other tasks build on.

## When it trips

Two causes, and no others:

- **`irreversible`**: the next step cannot be reversed by a later "no", of one of four kinds: it
  destroys or rewrites data outside the worktree (`data`); it writes to a system outside the
  repository beyond what the settings already allow, such as the tracker's ticket (`system`); it
  sends something to a person (`person`); it spends money (`money`). No level of the ladder takes
  such a step.
- **`criteria`**: no option of the ladder keeps the outcome the owner approved. A pick that changes
  the RULE of an approved criterion is such a case. A pick that changes only its example is a
  criterion change with its record (`stages/build.md`, "A choice in the build"), and the pull
  request is not green for it.

A task that takes three hours where one was expected meets neither, and goes on: the review
document shows its time ("An overrun stops nothing", the owner, 2026-11-20). A builder that is not
the lead never trips it: it stops its task with the question in its report, and you take it from
there.

## How it trips

1. **Commit what the task has**, in the worktree: a dropped task's worktree goes, and only its
   branch stays. The command refuses a worktree with work that no commit holds.
2. **`handoff.md`** in the task directory, whole, in the form of `SKILL_DIR/templates/handoff.md`.
   The lead writes it unless the plan talk trips the breaker. Then the defender alone writes
   it while the lead waits. Read the existing handoff first when there is one. Follow the
   task record on every conflict. Carry forward the reasons, the limits still in force and
   each failed attempt with its cause. Give each its file and line. A fresh agent goes on
   from it, maybe a week later.
3. **`breaker.md`** in the task directory, in the form of `SKILL_DIR/templates/breaker.md`, which
   says each part and why. Read `SKILL_DIR/prompts/writing.md` first. His Inbox opens with its
   case, asks its options by their `A: LABEL` heads and recommends the bold one, then shows the
   options and the recommendation, the rest folded. A picture of `media/` when the case shows on
   a screen. The board draws it as a page; write it as one, never as a bare question with a
   paragraph. The record keeps it as `breaker-N.md`, N the breaker's number, one for each
   breaker.
4. **Make its page, then record it.** Make the page from `breaker.md` with `load-skill` of
   plannotator-visual-explainer: the decision first, the reasoning folded, then its Markdown. Keep
   it with `lem --repo WORKTREE task explainer SLUG --kind breaker --page HTML --markdown MD`,
   which prints its NAME. No builder works meanwhile.

   ```bash
   lem --repo WORKTREE decisions breaker SLUG --cause irreversible|criteria [--irreversible data|system|person|money] --explainer NAME
   ```

   It refuses a document that lacks a part, a missing `handoff.md` or page, and a second breaker
   while one waits; it records the stop with its number N and its page, and holds the task with
   the line `breaker N waits for the owner`, which is what the board and Lem read. Its `say` is
   the breaker's one line: the breaker in plain words, the link to the task's thread in his Inbox,
   and that he may type his answer here. With the skill missing, run it without `--explainer`: it
   blocks the task, and its `say` names `lem doctor`; say it, and wait.
5. **Then**, as a lead: `report.md` with the breaker under "held", as `stages/build.md` ends, and
   wait in this session for the owner (`prompts/session.md`, "While the owner is needed"), with
   the `say` of step 4 as your one line, and ask nothing more. As a defender: stop; the lead's wait for the talk ends on the
   state, and the lead takes the breaker up in its session.

## After it

The board puts the document first on the task, and its "Waits for you" tells him. He answers
one of three ways: he helps, in a talk about the document in the task's session; he starts it
again, from the base with what it learned (his "start again", or his pick of Start again;
`stages/again.md`); or he drops it (`/lem drop SLUG`). `/lem resume SLUG` goes back to the talk
after a drop. A document written before this release may still offer a park in its first
paragraph, which stays as it was written: his "park" to it runs nothing and gets one line in the
task's session, "The answers to breaker N are its options, start again and drop.", and the breaker
still waits. The breaker's question has one place, the task's thread in his Inbox, which the
board's server sends (`inbox-reply`): it asks the document's options, Start again and Drop, his
pick of an option is his help and his decision, which you record and build (below), his pick of
Start again is `lem task again SLUG --reply ID` and no decision (`stages/again.md`), and his own
words there are a talk. His words typed in this session are the one exception: they answer it as his reply
there would, and the server withdraws the question in the Inbox at its next look.

- **The talk.** You stand in for the lead that tripped it, or you are that lead: answer from the
  document, `handoff.md` and the code. "What do the experts say?" is the document's line of the
  ladder; his "ask them again" is `load-skill` of `lem-ask-expert` with the question in words, and
  the dialectic and the panel are his to call the same way.
- **His decision** is one record: `lem decisions log SLUG --by owner --breaker N --what WHAT
  --chose "WHAT HE DECIDED" --why "HIS REASON, IN HIS WORDS" --typed "SENTENCE"`, with `--words`
  for his own words when they are not the `--chose` text. `SENTENCE` is the proof of his word: one
  whole sentence of a message he typed here after the breaker stopped the task, as he typed it.
  His pick of an option in his Inbox takes `--reply ID` in place of `--typed`, with that option's
  label as `--chose`; his pick of Help names no choice, and the talk's decision takes a sentence he
  types. Lem refuses the record with no proof, or with his word from before the stop: then ask
  him. When you cannot tell what he decided, ask him again. Then
  build what he decided, in this session, from `handoff.md`, the breaker's document and that
  record. A
  criterion his decision changes gets its record, `lem decisions criterion ... --decision ID`, and
  `--typed` when he typed his help here. The same write asks his Yes or No on it, here or in his
  Inbox thread: a line, or a page when the criterion has a chart on record, or its text before or
  after the change holds a picture, a table or a drawn fence. That page asks his approval, so it
  takes `--explainer NAME` of a `--kind question` page made as above, and Lem refuses it without
  one (`explainer-missing`). Its `say` is your line;
  until he answers, the pull request is not green and no other change of that criterion is
  recorded (`criterion-asked`). His No records it back;
  Lem asks him there what it should say, also alone: never word it; only its work waits. Record
  his words the same way: Lem asks their Yes or No too. `lem ask show SLUG` has each.
- **He leaves the talk with no decision**: leave the breaker on the record and wait in the task's
  session for his help, his start again or his drop.
