# A task that ends answered asks the owner its choice

careful: yes, because "A decision that is the owner's is taken without him" is in reach: the change decides whether the choice an answered task leaves reaches the owner, and what happens to his pick.

## Acceptance criteria

Size: full, because the change decides how a choice of the owner reaches him, which a topic of the project names, and a plan never takes the fast track.

1. A task that ends answered and leaves the owner a choice puts that choice in the task's thread of his Inbox before it ends.
   1. Task inbox-link-opens-on-phone finds no bug: the link already opens on the phone.
   2. Its report gives the owner three options for the real fix, and recommends option A.
   3. Before the task moves to answered, its thread in his Inbox holds one question with the three options, A first.
   4. The board shows the task as answered, with its answer line.
2. While no answer comes, the question waits in his Inbox thread and the task's session stays open; a pick that asks for a change of code opens a new task from the report, with its own pull request, and the answered task changes no code; the session closes after it acts on his pick.
   1. 08:05. inbox-link-opens-on-phone is answered, and its question waits in his Inbox thread.
   2. 10:33. On his phone he picks option B, which asks for a change of code.
   3. The task's session opens a new task from the report, with option B as its ask, and that task ends in its own pull request.
   4. Then the session of inbox-link-opens-on-phone closes.
3. In a task that goes alone, Lem takes the recommended option of that choice, its pick and its reason show on the task's page on the board, since an answered task has no pull request, and the session closes with no wait.
   1. A task he sent alone finds no bug, with options A (recommended), B and C.
   2. Lem takes A, and the task's answer line on the board says "took A" with the report's reason for A.
   3. Nothing waits in his Inbox, and the session closes.
4. An answer that leaves him no choice ends as today, with no question: a question task that asks how often the guard wakes a session ends answered with its answer line, and his Inbox gets nothing from it.

## How it works

```mermaid
flowchart TD
  A["The investigation ends: not a bug, or an answer"] --> B{"Does the report leave the owner a choice?"}
  B -->|"no"| C["The task ends answered, and the session closes"]
  B -->|"yes"| D{"Does the task go alone?"}
  D -->|"yes"| E["Lem takes the recommended option and logs it"]
  E --> J["The answer line names the pick and its reason"]
  J --> C
  D -->|"no"| F["One question in the task's thread of his Inbox"]
  F --> G["The task ends answered, and the session stays open"]
  G --> H["His pick comes back to the session"]
  H --> K{"Does his pick ask for a change of code?"}
  K -->|"yes"| L["A new task from the report, with its own pull request"]
  K -->|"no"| I["The session closes"]
  L --> I
```

## Tasks

1. **The paths *not a bug* and *answer* put a choice to the owner** (criteria 1 to 4). In `skills/lem/stages/investigate.md`, step 4, the two paths that end `answered` get one shared rule: when the report leaves the owner a choice, the session puts it through `ask-owner` (one choice block with the report's options, the recommended one first, each option's label the change itself in a few words and never a bare letter, since the record keeps only the label, `src/lem/model/asks/made.py`, `question_of`, and the prune takes the report and the ask's file after `state.keep_days`: plan talk, question 7) before `lem task move SLUG answered`; the move and `lem land clean` follow at once; the session then stays open, takes his answer as `ask-owner` says, acts on his pick as on his typed word (a pick that asks for a change of code opens a new task from the report, step 5, and the answered task changes no code; a pick that names a command for him, as `lem serve door on` in option 1 of `inbox-link-opens-on-phone`, runs that command, since his pick is his word for it; a pick that asks for nothing more is its record), and closes only after that (`prompts/session.md`, "The end"). The stage reads the put's result, never the word "alone": when `lem ask put` gives picks back (a task that goes alone by his word on it or by his "busy", `src/lem/model/owner/alone.py`, `takes_options`), it took the recommended option itself, logged as a decision of Lem's whose why is only "the task goes alone" (`src/lem/model/asks/alone_put.py`, `pick_of`, with `alone_picks.WHY`); so the line of `lem task move SLUG answered` names the option taken and the report's reason for it, which the board shows, and the session closes with no wait. A night's task keeps its own path: its ask goes to his Inbox and gives no picks, and its session waits as one with him does. Lem's pick starts nothing: no new task and no step, since a task opened from it would run with no word of his and could reach the merge agent (decision 5); the answer line names the option taken, the report's reason for it and how he starts it (`/lem new` with the report's path, or the command the option names), and the session closes. An answer with no choice ends as today. The file stays within its limit of 1508 words in `tests/unit/texts/word_limits.toml` (it is at 1508 on the base, `wc -w`), so the new words come out of the same file: the two paths repeat the move, the ticket's "answer" and the clean, and the paragraph after them repeats the tracker's order; say each once. The last sentence of step 4, "A task that ended here closes its session last", says that the close waits for his answer when a question went out. The same task edits the backlog item `docs/backlog/a-task-that-ends-answered-leaves-its-choice-for-the-owner-only-in-its-terminal.md` so that it holds only what stays undone, the plain answer as one message (decision 2), with its title and its `where` line made true for that part. It also files two items, by rule 6 of the builder's standing rules: one for what the experts named outside this task, that an answered task whose choice waits in his Inbox has no row under "Waits for you" (`src/lem/model/owner/waiting.py`, `rows_of`, gives an ended task only its session and cleanup rows); and one for his "go alone" or "busy" that changes nothing on an answered task whose ask waits (decision 1). Its test: `.venv/bin/python -I -B tests --level unit tests/unit/texts` green, and `.venv/bin/python -I -B tests --level gates` green. The commit names task `inbox-link-opens-on-phone` (2026-12-03) as the task that showed the need.

## Decisions

1. **The question goes out first, then the task ends `answered`, and the session waits after the move.** The board server's guard watches a task in `building`, `ready` or `landing` with no hold (`src/lem/app/sessions/guard_rule.py`, `watched`): a session that waits hours for his answer in `building` would get `lem: SLUG status` after 45 minutes and a fresh session beside it 10 minutes later. An `answered` task is not watched, and no command of `lem ask` refuses a task by its status (`src/lem/app/asks/`, no read of `ENDED`), so the ask, its reply and `lem ask took` work on it. His reply comes into the session that sent the ask, as `ask-owner` says. It rests on that code, on the item's own fix, "before the move to `answered`", and on criteria 1 and 2, whose cases show the task answered while the question waits. Its cost (plan talk, question 1): while the question waits the task has ended, so his "go alone" on it is refused (`src/lem/model/decisions/book.py`, `writable`, through `src/lem/app/owner/heard.py`, `on_task`), the sweep of his "busy" passes over it (`src/lem/app/owner/busy_marks.py`), and the question waits for his own pick. Nothing else waits behind it, since the answered task builds nothing. The stage text says this in one sentence, and the task files one item: a word of his on an answered task whose ask waits takes that ask's recommended option.
2. **A plain answer goes to no Inbox message in this task; the item keeps that part.** No command of Lem sends a message as a task's session: `lem ask put` takes only an ask with question blocks (`src/lem/app/asks/checked.py`), and `prompts/session.md` says a session sends nothing to his Inbox but its own questions. A new command for it is a mechanism, and a plain answer leaves no decision of his, so it is not of the contract class of the night's list (`critical-a.md`, item 26); the board shows the answer's line on the task. The task runs `lem task keep-item` with that part, and the item stays.
3. **The fast track's builder that finds its criterion already true gets no branch here.** The ask and the item name step 4 of `stages/investigate.md`; decision 2 of the task's record logs it.
4. **The personas flagged criteria 1, 2 and 3, and the ladder settled each** (the task goes alone, so the flags climbed from the dialectic). Criterion 1 stays as written: both experts, of two families, held that the terminal at the Mac breaks the one-place ruling, and that a board row is app code for an item (decision 7). Criterion 2 takes the new task from the report, no code in the answered task, and the close after his pick; the experts split, so it is the lead's pick, unsettled (decision 6). Criterion 3 takes the pick and its reason on the task's page; the dialectic found no break (decision 5). The second read flagged the same three criteria again; each keeps the ladder's pick.
5. **His pick that names a command runs it, a pick that asks for nothing more ends with its record, and Lem's own pick starts nothing.** The second read asked what a pick with no code does, and what Lem does when its own pick in a task that goes alone asks for code. His pick follows criterion 2; the plan talk (question 5) found a pick with no code that still asks for a step, option 1 of `inbox-link-opens-on-phone` ("he runs `lem serve door on` once"), so his pick of such an option runs the command it names, and only a pick that asks for nothing more is its record alone. Lem's pick only records the option and its reason (criterion 3), and the answer line says how he starts it. The plan talk (question 2) found why Lem's pick may not open a task: `lem task open` makes the new task `with-owner` with no review mark (`src/lem/app/tasks/opening.py`, `fresh`), so on a repository with `branch.land = "agent"` the merge agent could merge a change that only Lem chose (`src/lem/model/landing/merge.py`, `authority`), against the ruling that a task he sent alone is never merged by an agent; and `lem task alone` on the new task would record a "go alone" he never said. This changes the task record's decision 8, which read `ask-owner`'s "act on each pick as on his answer" for Lem's pick too: for an answered task, the stage text is the narrower rule. It costs him one `/lem new` with the report's path when he wants Lem's pick built.

## What it will not verify

- A stage text has no test of its own: its test is a real task that ends answered with a choice (AGENTS.md, "Checks").
- His reply after the session is gone (agterm relaunched before he answered): the board server wakes only a live session of the task (`src/lem/app/asks/woken.py`), and an answered task gets no new one (`src/lem/model/owner/need.py`, `needs_agent`), so the reply waits unread. This plan does not change that.
