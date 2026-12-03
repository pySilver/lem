# The rulings that change with Lem on Plannotator

This page is step 1 of the plan `docs/plans/2026-12-03-lem-on-plannotator.md`. It lists each of
your rulings in `docs/rulings/rulings.md` that the move changes. For each one you see today's
words and the words that I propose. Your day, 2026-12-03, goes at the end of each changed bullet.

**Round 3.** Four of the round-2 questions are settled and marked. Two questions are open: the
simple questions in A2, rewritten after your note, and the new C3 for "go alone" at any point. B1
now explains Copier and names the source of the shared rule. Answer the two, mark up anything else,
and send.

After your answer I write the list in one commit, by the rules of `AGENTS.md`: a new ruling takes
the place of the old one, and git keeps the old words.

## Part A: the board, the pages and the phone

### A1. The monitor (line 241) and "The board is a view" (line 264)

**Today:** "The monitor is required: a board of all tasks, and the board of one task on request,
'as beautiful as it is now or better'." And: "The board is a view: a row that waits links to the
task's session at the Mac and to the question's thread in the Inbox on the phone, and he answers in
either place."

**Proposed (one bullet in place of both):** **The Plannotator Board is the monitor: one card for
each task, which Lem makes, keeps and moves, and the agents of a task make none.** The card's line
says what the task waits for, and a card that waits links the task's thread in the Inbox. The Board
only shows: Lem's code, not a card, answers or merges.

**The columns.** A task's card moves by its phase. Lem moves it; your moves are read as below.

| Column | A task's card is there when |
|---|---|
| Backlog | It is an item of `docs/backlog/` with `worth: later` or `worth: yes`, and no task works on it |
| In progress | Its interview, its criteria, its plan or its build runs. `/lem <ask>` puts a new task here |
| Todo | You approved its criteria, and it waits for its turn (a task ordered after another one) |
| In review | Its pull request is open. The card's "You:" line says when the merge is yours |
| Done | It merged |
| Cancelled | It was dropped, with the reason |

**What "start" means.** Plannotator gives Lem no event when you move a card or press Start. Lem's
server reads the Board on each of its ticks and sees a move that you made. Start sends a message to
a session that Lem cannot choose, so Lem does not use Start. A start of a backlog item is the start
of its interview, as `/lem` with the item's path starts it today. Nothing plans or builds before
your yes to the criteria.

:::question
What does your move of a card out of Backlog do?

1. You drag the backlog item "retries of a failed export" to "Todo" or "In progress", on the phone.
2. At the next tick, Lem's server sees that you moved it.

- [x] Lem opens a task session for the item, with no focus, and its interview asks you its first question (on the phone, in the Inbox)
- [ ] Nothing: a task starts only from `/lem` at the Mac, and the card goes back to Backlog with a line that says so

Recommended: Lem opens a task session for the item, with no focus, and its interview asks you its first question (on the phone, in the Inbox)
Why: the interview is the discussion, so a task still starts from a talk with you, and you can start one from the phone
:::

:::question
What happens when you cancel the card of a task that runs (not a backlog item)?

1. The task "csv export" builds.
2. You cancel its card on the Board.

- [x] Lem asks in the task's Inbox thread: "You cancelled the card of csv export. Drop the task?" The task goes on until you answer
- [ ] Lem drops the task at once, and its branch keeps its commits
- [ ] Lem puts the card back and says in the thread that a task is dropped only from its session

Recommended: Lem asks in the task's Inbox thread: "You cancelled the card of csv export. Drop the task?" The task goes on until you answer
Why: a cancel on a small screen can be a slip, and a drop ends the task for good; one question costs you one tap
:::

### A2. How Lem asks (line 243)

**Today:** "Lem asks through its question page, and after his yes one page holds all he needs to
decide or to start a talk. 'every question goes via huddle, unless its something fixed choice,
trivial, without additional context'; the page is `lem-ask` ..."

**Proposed:** **Lem writes each question once, as markdown with question blocks: at the Mac it
opens as a Plannotator page over the task's session, and when he is away it goes to the task's
thread in the Inbox; after his yes one page holds all he needs to decide or to start a talk.**
"ideally I should be able to answer anywhere"; a page he closes sends the agent back to the chat,
and it opens no page again by itself. The page has "step by step user stories and flow charts",
"If we choose this, then story ends that way".

**Simple questions (round 3).** You asked what Plannotator does by default. Its own rule, which
its hook gives each Claude Code session on your Mac, is: a question that only you can answer goes
to the Inbox, and "A decision in the Inbox stays there: when the person writes here, say what
waits and link its thread, but never also ask it in the chat". So the question lives in one place,
the Inbox, and the chat only points to it. That covers your case: you leave the Mac just before you
see a line in the terminal, and the question is already on your phone.

Plannotator also lets you answer in your own words: when your reply in the chat answers an open
Inbox question, the agent closes it with `answered_in_reply`, and the card shows your words. The
cost of the copy is one Inbox call when the agent asks, and one when you answer at the terminal (an
unmeasured estimate: a few hundred tokens each).

:::question
Where does a simple question (yes or no, a name, "go ahead?") go?

1. In the interview of "csv export", the agent asks: "Is the file name `export.csv` right?"
2. You leave the Mac before you read it.

- [ ] Plannotator's way: the question goes to the task's Inbox thread; in a talk at the Mac the agent also writes it in the terminal with the thread's link; an answer at the terminal closes the Inbox question
- [ ] By the phase: a line in the terminal in the interview and the criteria, the Inbox only in the build and the landing
- [ ] The terminal only

Recommended: Plannotator's way: the question goes to the task's Inbox thread; in a talk at the Mac the agent also writes it in the terminal with the thread's link; an answer at the terminal closes the Inbox question
Why: no question is lost when you leave, you answer in either place, and it is the rule Plannotator's hook already gives each session
:::

### A3. The board's look (line 248)

**Today:** "A page for the owner has the board's look. Every page links
`skills/lem/assets/lem.css` ..."

**Proposed:** remove. The pages are Plannotator's.

### A4. Lem's server (line 250)

**Today:** "What reaches across tasks is the board server's. It runs `lem land merged` and a
landed task's cleanup ..., and wakes a task's session; it never types into a session, selects one
without his click, closes one or decides."

**Proposed:** **What reaches across tasks is Lem's server, which has no pages.** It runs `lem land
merged` and a landed task's cleanup (the plan's step 5 that he approved), wakes a task's session,
and brings his Inbox reply to the task's current session; it never types into a session, selects
one without his click, closes one or decides. A task's session closes itself after its landing.

**Who closes a finished session.** Not you. The rule above is about the server only. A task's own
session closes itself as the last act of its landing (`skills/lem/stages/land.md`, line 790), and
an old session closes itself after an update when you are not in it (`docs/update.md`). This
proposal adds that sentence to the ruling, so that nobody reads the rule as yours.

### A5. The board as a served app (line 253)

**Today:** "The board is a served app, Hotwire, rendered on the server, with no database ..."

**Proposed:** remove.

### A6. The board's icons (line 255)

**Today:** "The board's icons are a subset of Font Awesome Pro, in the repository, under his
license ..."

**Proposed:** remove. The icons leave with the board.

**The favicon stays.** These are the Font Awesome Pro icons of the board's buttons
(`skills/lem/assets/vendor/board-icons.json`). The site's favicon is Lem's own mark,
`assets/lem-mark.svg` (`zensical.toml`, line 54, and `landing/index.html`, line 8), and it stays.

### A7. The way from the phone (line 258)

**Today:** "Tailscale is the way from his phone, and nothing supervises the server. Only his
tailscale login gets in, never through Funnel ... The SessionStart hook and `lem board` start the
server, no login item."

**Proposed:** **The Plannotator Inbox is the way from his phone, over his tailnet or Cloudflare
Access, and nothing supervises Lem's server.** Lem's server has no door of its own. The
SessionStart hook starts the server, no login item.

### A8. The note of an update (line 269)

**Today:** "A newer install replaces the board server at once, and the board says once that Lem
was updated, and to which version ..."

**Proposed:** **A newer install replaces Lem's server at once.** The note goes with the board.

**Why the note can go.** You asked for it on 2026-11-27, when a release replaced the board server
under your open board. Without the board nothing is open to replace. Each release of the plan's
standing word S1 ends with a message to you from the session that made it. A note of its own
would come once for each release, on each Mac.

:::question
Does Lem send its own note when it was updated?

- [x] No: the note goes, and the release's own report tells you
- [ ] Yes: one Inbox message in a thread named "Lem updates", once on each Mac

Recommended: No: the note goes, and the release's own report tells you
Why: releases come often (12 tags from v0.4.7 to v0.4.18 on 2026-12-02 and 03, by `git for-each-ref`), and the session that releases already tells you
:::

### A9. Done (line 281)

**Today:** "The Done column shows the newest ended tasks, and one setting says how long an ended
task's files stay ..."

**Proposed:** **The Plannotator Board shows the ended tasks in Done for 7 days, and one setting
says how long an ended task's files stay.** "keep `last N` done items"; one machine may set its own
number in its `.lem/settings.local.toml`, not in `machine.toml`.

### A10. The focus (line 234)

**Today:** "... Only his own act selects a session (his pick in the picker, his click on the
board, `lem board --follow`); one that waits for him shows it by its mark in the sidebar, 'Waits
for you' and his Inbox."

**Proposed:** keep the rule; the words in parentheses become "(his pick in the picker, his click
in agterm)", and the last words become "by its mark in the sidebar and his Inbox". A question page
over a task's session opens with no focus.

### A11. The site's switch (line 318)

**Today:** the bullet ends: "The board is out of it: it 'stays dark only'."

**Proposed:** keep the rule; that last sentence goes.

### A12. A merge that is yours on a moved base (line 209)

**Today:** "... his row and his Inbox question stay ..."

**Proposed:** "his card and his Inbox question stay". Nothing else changes.

## Part B: what Lem needs, and who Lem is

### B1. The desk (line 45)

**Today:** "Lem is his one desk for work in a repository, and its core is the path from a request
to a merged pull request."

**Proposed:** **Lem is his way of work in a repository, and its core is the path from a request to
a merged pull request; Plannotator is the desk that shows it.** A helper stays in the core when a
step of the path uses it, and he can then call that step by hand.

**Your style guides (not a change of this ruling).** A style guide for Django, Python, JavaScript
and HTML with Hotwire, Stimulus, Web Awesome and Font Awesome is not Lem's, as you say. Your shared
rules already put it in each repository's own `AGENTS.md`. The source: `~/.agents/AGENTS.md`, your
file of shared agent rules (Claude Code reads it as `~/.claude/rules/00-shared.md`), lines 5 to 7:
"Only rules that hold in every repository, in any language, with any stack belong here. Anything
stack-specific lives in the repository's own root doc."

What makes it play together with Lem is that every new project starts with it, and that an old
project gets each later change of the guide. The usual tool for both is a project template.

**What Copier is.** An open-source command-line program in Python (`copier-org/copier` on
GitHub). It makes a new project from a template: a git repository of files with blanks, such as
the project's name. `copier copy TEMPLATE FOLDER` makes the project and records which template and
which answers made it. Later, `copier update` in that project "Updates the subproject by applying
the latest template changes" (Copier's docs, "Updating", read 2026-12-03). So your Django template
would hold your `AGENTS.md` section, your ruff and ESLint settings and your Hotwire, Stimulus and
Web Awesome setup, and each project would take a change of it with one command. The better-known
cookiecutter makes projects but does not update them.

Lem then reads the project's `AGENTS.md` and its linters, as it does today. This is a separate
task, and I add it to the backlog, not to this plan.

### B2. What is required (line 61)

**Today:** "agterm, the mailbox chat and revmux stay required. ... agdoc and plannotator-tui are
recommended ..."

**Proposed:** **agterm, the mailbox chat, revmux and Plannotator, with its Inbox and its Board, are
required.** agterm is a hard dependency: Lem does not run outside it. "If one decide to use
opionated approach then Plannotator beign open become a requirement". agdoc and plannotator-tui are
recommended, and Lem installs one only on a developer's yes.

**Rex.** Your question about Rex against agterm is with a research agent now. Its answer comes in
my reply to this round, not on this page, and it changes nothing here.

## Part C: the pick by time, parked

### C1. Away (line 220)

**Today:** "Lem takes him as away only by his own settings: after his minutes with no message from
him, a task takes the recommended option of a question that waits for him ..."

**Proposed:** **The pick by time is parked: a question that waits for him waits for his answer,
and Lem counts the tasks that waited on a question past his yes, and how long.** The count says
when to build it again; a backlog item keeps its design.

### C2. The document of an event (line 195) and the destructive step (line 228)

**Today:** "A task that took an option by his settings is never merged by an agent: he reads one
document of the event ..." And: "A step that destroys something while the build runs is never
taken by his settings."

**Proposed:** see the question below.

**A task you send alone.** Lem already runs a task with no question to you: a task of the night.
Lem writes and approves its criteria itself (`lem criteria approve SLUG --file ... --alone`), its
builder starts with no wait, and its pull request is not green because you did not approve the
criteria, so the merge agent calls you (`skills/lem/stages/new.md`, lines 390 to 419). Your
"/lem go alone" can take the same path. One change is needed: today `lem criteria approve`
refuses `--alone` for your own request and for a task of the day (line 393), so the words "go
alone" in your ask lift that refusal for that task. Its price is the one you named: you review the
pull request yourself.

:::question
Can you send a task alone, and what happens to the two rulings?

1. You type `/lem go alone: add retries to the csv export`.
2. Lem asks you nothing: no interview, no criteria page.
3. It writes the criteria itself, the ladder decides, and a step that destroys something still waits for you.
4. The pull request says it is not green because you did not approve the criteria, and you review it and merge it yourself.

- [x] Yes: line 195 becomes "A task he sent alone is never merged by an agent: he reviews its pull request", and line 228 becomes "A step that destroys something while the build runs waits for him, also in a task he sent alone"
- [ ] No: no task skips its questions; remove both rulings with the pick

Recommended: Yes: line 195 becomes "A task he sent alone is never merged by an agent: he reviews its pull request", and line 228 becomes "A step that destroys something while the build runs waits for him, also in a task he sent alone"
Why: it is the night's path, which is built and tested; the cost is the words in the ask and one refusal that they lift
:::

### C3. Go alone at any point, and how far (line 218)

**Today:** "A task runs with him or alone, and he can let go at any stage. At the end he reads
what was decided and why, and what was built and why." (2026-11-17 and 2026-11-18)

**Your note of round 2:** go alone at any point, for example in the middle of an interview; and
"go alone with planning", which stops for your review before the build spends tokens. "By default
it can be latter" (the pull request).

**Proposed:** **A task runs with him or alone, and he can let go at any stage, with two ends:
"go alone" runs it to a pull request that he reviews, and "go alone, plan only" stops after the
plan for his read of the criteria, the decisions and the plan.** Said in the middle of a talk,
the rest of the talk's questions take their recommended options, each logged. At the end he reads
what was decided and why, and what was built and why; after "plan only" he can rule that a part be
done again, and then let the build start.

:::question
Are these the right words for the two ends?

1. In the interview of "csv export", after the third question, you type `go alone, plan only` and leave.
2. The agent takes the recommended option of each question left, writes the criteria, and the lead plans.
3. The task stops. Its Inbox thread gets one message: the criteria, the decisions with their reasons, and the plan.
4. Later you rule: "redo criterion 2", or "build it".

- [ ] Yes: `go alone` (to a pull request) and `go alone, plan only` (stops after the plan)
- [ ] The same two ends, with other words (write them as a note)

Recommended: Yes: `go alone` (to a pull request) and `go alone, plan only` (stops after the plan)
Why: two short phrases in plain words, said in the session or as a reply in the Inbox, need no new command
:::

## Part D: the backlog

### D1. The backlog and the trackers (line 275)

**Today:** "Linear and GitHub Issues, and the local backlog stays local. `[tracker] kind` is
`linear` or `github`. A backlog item is never mirrored to a tracker, and Lem makes no ticket from
one unless he asks."

**Proposed:** **Linear and GitHub Issues; the backlog stays files in the repository, and Lem shows
its live items on the Plannotator Board.** `[tracker] kind` is `linear` or `github`. An item with
`worth: later` or `worth: yes` shows as a Backlog card, one way from its file; his cancel of a card
sets the item to `worth: no` with his reason; Lem makes no ticket from an item unless he asks.

## Part E: rulings of events that are over (the size work)

These four bullets record something that happened or that a file now holds. The proposal is to
remove each one. Git keeps them.

| Line | Bullet | Why it can go |
|---|---|---|
| 54 | "The release of the reshape reads no record of the Lem before it: his repositories start over." | The reshape ended with 0.4.0 on 2026-11-27 |
| 69 | "Python 3.11 stays, in the modern form, until Lem brings its own Python ..." | Lem brings its own Python: `pyproject.toml` says `requires-python = ">=3.14"`, and `src/lem/python.py` is gone |
| 136 | "The first run is in a scratch repository, then in a real project." | Both runs happened |
| 373 | "Two reviews of the release, and what the session took." | A record of two reviews, not a rule |

## Your answer

:::question
Do the proposed words go into the rulings list, except where you marked a row?

Each row that you marked takes your words, or today's words where you wrote "keep". Each row
with no mark takes the proposed words.

- [x] Yes, with my marks
- [ ] No, we talk first

Recommended: Yes, with my marks
:::

Your answer of round 1. The rows that the questions above decide take the option you pick there.
