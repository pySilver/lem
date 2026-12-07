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
2. **`handoff.md`** in the task directory, whole: what is settled, what is open, the next step, and
   what was tried and failed, each with its file and line. A fresh agent goes on from it, maybe a
   week later, and knows nothing else of your context.
3. **`breaker.md`** in the task directory, in the form of `SKILL_DIR/templates/breaker.md`, which
   says each part and why. Read `SKILL_DIR/prompts/writing.md` first. His Inbox shows the options
   and recommendation first, the rest folded. A picture of `media/` when the case shows on a
   screen. The board draws it as a page; write it as one, never as a bare question with a
   paragraph. The record keeps it as `breaker-N.md`, N the breaker's number, so each breaker of the
   task keeps its own document.
4. **Record it**:

   ```bash
   lem --repo WORKTREE decisions breaker SLUG --cause irreversible|criteria [--irreversible data|system|person|money]
   ```

   It refuses a document without one of its parts, a missing `handoff.md` and a second breaker while
   one waits; it records the stop with its number N and holds the task with the line
   `breaker N waits for the owner`, which is what the board and Lem read. Its `say` is the
   breaker's one line: the breaker in plain words, the link to the task's thread in his Inbox,
   and that he may type his answer here.
5. **Then**, as a lead: `report.md` with the breaker under "held", as `stages/build.md` ends, and
   wait in this session for the owner (`prompts/session.md`, "While the owner is needed"), with
   the `say` of step 4 as your one line, and ask nothing more. As a defender: stop; the lead's wait for the talk ends on the
   state, and the lead takes the breaker up in its session.

## After it

The board puts the document first on the task, and its "Waits for you" tells him. He answers
one of three ways: he helps, in a talk about the document in the task's session; he parks the
task (`/lem park SLUG`); or he drops it (`/lem drop SLUG`). `/lem resume SLUG` goes back to the
talk after either. The breaker's question has one place, the task's thread in his Inbox, which the
board's server sends with the same three answers (`inbox-reply`). His words typed in this session
are the one exception: they answer it as his reply there would, and the server withdraws the
question in the Inbox at its next look.

- **The talk.** You stand in for the lead that tripped it, or you are that lead: answer from the
  document, `handoff.md` and the code. "What do the experts say?" is the document's line of the
  ladder; his "ask them again" is `load-skill` of `lem-ask-expert` with the question in words, and
  the dialectic and the panel are his to call the same way.
- **His decision** is one record: `lem decisions log SLUG --by owner --breaker N --what WHAT
  --chose "WHAT HE DECIDED" --why "HIS REASON, IN HIS WORDS"`, with `--words` for his own words
  when they are not the `--chose` text. When you cannot tell what he decided, ask him again. Then
  build what he decided, in this session, from `handoff.md`, the breaker's document (`breaker-N.md`)
  and that record. A
  criterion his decision changes gets its record, `lem decisions criterion ... --decision ID`, with
  his decision's number, and `--typed` when he typed his help here: the change is his, and the
  pull request is not held back for it. The same write asks his Yes or No on it, a line here or
  his Inbox thread, and its `say` is your line; until he answers, no other change of that
  criterion is recorded (`criterion-asked`). His No records the change back: ask him, in the
  same place, what the criterion should say; only the work that needs it waits. `lem ask show
  SLUG` finds such a question that waits.
- **He leaves the talk with no decision**: leave the breaker on the record and wait in the task's
  session for his help, park or drop.
