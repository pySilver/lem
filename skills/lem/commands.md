# The owner's commands and words

Read when the owner types a `/lem` command, or when his plain words ask for a task or could mean
two things (`SKILL.md`, "Before any subcommand").

## Subcommands

`/lem` runs in any session: a task's, or one of no task. Read the stage file when the subcommand
runs, and follow it. Do not read the others. In a task's session, an order on a task with no task
named means that session's task, as "When his words could mean two things" below says.

| Subcommand | Does | Read |
| --- | --- | --- |
| `new <what>` | opens the task (its directory, the ask in the owner's words, the talk that led to it), and one line asks him where its shape runs: in the session he typed it in (`here`) or in a session of its own (`new`), which says its type and its track in one line and runs it; on `new`, the session he typed it in says that line too, when it comes. An autonomous open, the night and a task's session ask no line and take `new`; after a `here` shape, the next phase opens in a session of its own. The fast track: one builder and the landing, and nothing waits. The standard track: the interview there, where a scout reads the code, the personas read the criteria, agents grill them against the code for obstacles and he gives his yes, then a fresh lead; a ticket or an item whose whole context is written skips the interview. A bug whose cause the ask does not show is investigated first, and a question ends with its answer. `<what>` may be a tracker's ticket, by its id or its URL | `stages/new.md` |
| `drop`, `hold-merge` `[<task>]` | the owner corrects a task: not wanted, or his merge after the merge agent's read ("I review this one"); `i-review`, the old name of `hold-merge`, still reaches it in this release. His plain words make a task careful until its merge, or take the standard track until its pull request exists | `stages/correct.md` |
| `again` `[<task>]` | the owner starts a task over, at any point before its merge, also as his answer to a breaker: the task ends as a drop ends it, its branch's tip stays under a tag, its worktree and branch go, an open pull request closes, and a new task with the same ask opens from the base with `learned.md`, what the first attempt learned. His plain words reach it ("A start again", below) | `stages/again.md` |
| `resume` `[<task>]` | the owner goes back to a task: a dropped one in a new task from its handoff and its branch, a dropped one the release stop of an older Lem blocked in a new request from its notes and its branch, and one parked with a release before this one in its own worktree | `stages/park.md` |
| `land [<task>]` | in a task's session, its landing; for a task that is `open`, the owner's word to merge it (`lem land merge --by owner --typed "LINE"`, his `/lem land` line as he typed it) | `stages/land.md` |
| `learn`, `retro` | a correction becomes an edit of the file that owns the step. The retro changes no file that git tracks. It proposes what came back. A fresh reviewer refutes the weak proposals and passes the rest with no item. The repository's review in his Inbox asks Keep or Drop on the most harmful. Only his Keep writes an item in `docs/backlog/`. His Drop records his no. A run that sent him a review keeps its session open for his reply in the review's thread, saves his picks and does what he asks there; any other run's session closes itself | `stages/learn.md` |
| `init` | onboarding: checks the machine, examines the project, interviews the owner, writes the settings and the draft profiles | `stages/init.md` |
| `night` | unattended: opens the smallest item of `docs/backlog/`, or N one after another (`/lem night N`), each in its own session that runs it without the owner to its pull request, and opens nothing while another task builds; never an item his Keep in a review wrote, which waits for his start. Where the project's `AGENTS.md` says its night proposes, it writes proposals for the morning's reviewer. Its session closes itself at its end | `stages/night.md` |
| `scan` | Lem's read across repositories, unattended or by hand, in any folder: one scan at a time on this Mac reads the task sessions of every repository Lem knows here since its last scan, and files what came back as one proposal for its cause in the repository that owns it; a fresh reviewer refutes the weak ones and passes the rest, which wait as open findings with no item for the owner's Keep or Drop in the scan's one review, filed under Lem's home folder and never in the repository's review, where his Keep writes the item in the repository that owns its cause, and the rest stays in the scan's report in Lem's home folder. A run that sent him a review keeps its session open and its claim for his reply in the review's thread, and the next scan takes that claim over; any other run's session closes itself at its end | `stages/scan.md` |
| bare `/lem`, `status` | the one list of what waits for the owner, at once: `lem waiting` writes one line for each thing that waits, in the board's order: first each line of an open that waits before its task exists, with its request, its short words and the session that asks it, then the waits of the tasks, each with the task, what waits and the session, the Inbox thread or the pull request where he answers it, and a line when the sessions or the forge are not known; the session says those lines as they are and writes nothing of its own. `status` says the same lines, then what builds and what ended today | `stages/status.md` |
| an old reviewer's item, his word to drop it | `lem proposals drop PATH` drops an old item in `.lem/state/backlog/`. `/lem new PATH` starts a task from it. For an item his Keep wrote, use its path in `docs/backlog/`, where the drop command does not apply | `stages/status.md`, "A reviewer's item" |
| `serve` | the board's server: `lem serve ensure` starts it when none runs, and you say where the board is, its `url`, and its `tailscale` address when the door is open | `stages/status.md`, "The board's server" |
| `serve tailscale`, or "put the board on my phone" | opens the tailnet door from now on (`lem serve door on`) and says the address the phone opens; `serve tailscale off` closes it (`lem serve door off`) | `stages/status.md`, "The board's server" |
| `serve join HOST`, `serve leave HOST` | another computer's boards on this one's address, under its name: `lem serve join HOST` or `lem serve leave HOST`; say the JSON's `said` | `stages/status.md`, "The board's server" |
| `serve restart` | ends the server and starts it again at the same address, in one serve lock (`lem serve restart`); with no server that runs, it starts one. Say the new `pid` and the `url`. While a merge of the server runs it refuses (`stop-waits`) with the merge's name: tell the owner to run it again when the merge ends | `stages/status.md`, "The board's server" |
| a helper | `/lem interview-me` loads `lem-interview-me` (`load-skill`): read `SKILL_DIR/../lem-interview-me/SKILL.md` by its path and follow it, with the rest of the line as its arguments. `/lem brainstorm` loads `lem-brainstorm` the same way, outside a task's session: it runs on this session's model and ends with his pick and its record in the conversation, written to a file only where he says; in a task's session the brainstorm comes from the interview's first ask (`stages/interview.md`, step 2). Plain words start one too, with or without `/lem`, in a session where `/lem` was typed once: "let's brainstorm this" (`brainstorm`), "interview me about X" (`interview-me`), "argue both sides of ..." (`dialectic`), "why does this keep breaking" (`root-cause`), "what would the experts say" (`ask-expert`), "how would the users take this" (`panel`). Outside a session where `/lem` was typed a shipped skill never starts by itself. Lem's stages load `ask-expert`, `panel`, the tracker's skill (`linear` or `github`, the one `tracker.kind` names) and `lem-gate` themselves: the gate is the first level of the ladder | that skill |
| anything else | an ask in plain words: `/lem the report dates must stay whole` is `new` with that sentence, also in another task's session. Words that plainly say one of the rows above go there, and so do the words of "What his plain words reach" below | `stages/new.md` |

### What his plain words reach

The owner learns no command for these: his plain words reach each, with or without `/lem`, and
the app keeps its commands for the agents. An old command typed from habit (`/lem plan WORDS`,
`/lem build`) reads as plain words, and still does what it did.

- **A plan only.** An ask with words that want its plan and no build yet ("plan only", "just the
  plan", "stop at the plan"; `/lem plan WORDS` too) is `new` with those words: the open records
  his wish (`stages/new.md`, "Open the task", step 3), the task takes the standard track, and its
  lead stops at the committed plan for his read. The interview's first questions ask it again,
  with that stop as Lem's guess (`stages/interview.md`, step 2).
- **His build.** In the session of a task whose lead stopped at the plan for his read (the state
  `planned` with the line `the owner reads the plan`), his "build it", "yes, build it", or a bare
  "yes" or "go", starts its build, with no task named. A "yes" to a question of the lead is the
  answer to that question, never his build. Elsewhere his words name the task, or a plan file of
  it, or get the one question below. His "start SLUG now" starts a queued task. Each is
  `stages/start.md`, "His word to build".
- **His careful word.** His "make it careful", "be careful with this one", or a correction of the
  first line that says the same, makes the task careful until its merge: the full review, not his
  merge (`stages/correct.md`, "His careful word"). The session says so back in one line.
- **The standard track.** His "not the fast track", "take the standard track", or "standard" to a
  task on the fast track takes the standard track with an interview until its pull request exists
  (`stages/correct.md`, "His word for the standard track"). The session says so back in one line.
- **A start again.** His "start it again", "start again", "start over" or "start it over" about a
  task, in any status before its merge, starts it over from the base with what it learned
  (`stages/again.md`). For a task that ended (merged, answered or dropped), Lem says that `/lem new`
  opens a new task.
- **A task set aside.** Lem keeps no task aside: words that ask to put one away for later ("park
  gift-note-in-export", "put it aside") run nothing and get one line, "Lem sets no task aside:
  gift-note-in-export goes on as it is, and what of it waits for you waits for your answer. /lem
  drop gift-note-in-export ends it.", also outside the task's session, where they would else read
  as a new request.

### When his words could mean two things

Take his words in this order, in any session:

1. **Words that name their target act on it.** A task by its name or the board's server settle
   which thing the words act on, with no question about it: "restart the board's server", typed in
   a task's session, restarts the server.
2. **In a task's session, an order with no task named means that task.** Words that fit one row
   of a task's own (`drop`, `hold-merge`, `land`, `again`, `resume`, his careful word, the standard
   track, or his build) act on that session's task, with no question: in the session of
   gift-note-in-export, "drop it" drops gift-note-in-export, and "start it again" starts it again.
3. **One question in one line, with your guess first, for the rest.** Words whose action fits two
   rows get it, also when they name their target: "I merge gift-note-in-export" fits `land`, his
   merge now, and `hold-merge`, his merge later, so ask "Keep the merge of gift-note-in-export for
   you, or merge it now? (hold/now)". So do words that fit a row of a task's own and name no target
   outside a task's session: "/lem drop" there gets "Drop gift-note-in-export? (y/n)", with the task
   the talk is about as the guess (`stages/correct.md`, "Which task"). Nothing runs before his
   answer, and his answer settles it.

A helper's name at the start of a line does not make the line its call. When the name is a part of
the thing the line speaks of, the line is an ask and opens a task: `/lem root-cause analysis
of the logs is slow`, `/lem panel layout breaks on a phone` and `/lem ask the payment provider for
a sandbox key`. Else the guide's three forms are calls: `/lem panel` with nothing but a file's path
after it, `/lem root-cause` with a defect after it (`/lem root-cause the export loses its last
row`), and `/lem ask-expert`, alone or with a question. When you cannot tell a helper from an ask, or one
helper from another, the one question names the two readings, your guess first: "Look for that cause
now, or open a task for it? (cause/task)". Each such question stays in the terminal.
Never a page for this.
