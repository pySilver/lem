# Lem on Plannotator: the process behind, Plannotator in front

> **Status: approved by the owner on 2026-12-03**, with one note (Mermaid in place of Pele, now in
> part 2 and step 9). Written that day by the maintaining session, from one discussion with the
> owner. Every cite of today's code is at `main` `97d0faf4c`. Nothing of this plan is built.
>
> **Changed by the owner on 2026-12-05**, in a talk on Lem across two machines: Lem's own board
> stays the monitor, and Lem makes no card on the Plannotator Board. Steps 1 to 3 are on `main`
> (`fedc40425`, `7ff770849`, `acdc630c6`). Steps 4 and 8 stop; step 5 keeps its messages and
> removes only Web Push; step 11 is new, and step 10 stopped the same day. Parts 1, 2, 4 and 8 say what holds now, and
> `docs/rulings/rulings.md` has the rulings of that day.

Marks: **[his word]** a choice the owner made in the discussion, with his words where they are the
rule; **[decided]** a choice of the maintaining session, open to him; **[test]** a fact a test of
2026-12-03 showed on his machines; **[untested]** a claim that rests on reading alone; **[ruling]**
a change of a ruling in force, which step 1 puts to him. Sizes come from `wc -l` on `97d0faf4c`.

## 1. The goal

The owner: "I see Plannotator as a good presentation layer, which is more powerful than we build
here in lem, but Lem strong approach would be what happens behind the scene." **[his word]**

Lem keeps the process: the shape of a task, the criteria he approves, the grilling, the plan, the
build, the review, the merge line, the lessons and each task's files. Plannotator becomes where he
answers: question pages at the Mac, and the Inbox on the Mac and the phone. Lem's board stays where
he looks. **[his word]** (2026-12-05; the plan first put the Plannotator Board in its place)

The pain it removes: "constant context switches". He wants "rich context when I answer questions",
and to answer several at once, at the Mac or on the phone: "ideally I should be able to answer
anywhere". **[his word]**

Plannotator's own docs draw the same line: "Plannotator is **not** an end-to-end software
factory. It does not provide autonomous execution, model routing, CI/CD, deployment, monitoring,
scenario validation, or a complete control plane" (docs.plannotator.ai, "What is an AI software
factory?", reviewed 2026-07-27).

## 2. What goes, what stays

| Part | Size | Fate |
|---|---|---|
| The board's pages: `src/lem/board/views`, `pages`, `push`, `ask`, `templates` | 17,922 lines | Stay, but `ask`, which went with step 3, and `push`, which step 5 removes |
| The rest of `src/lem/board/` outside `duties` (`acts`, `inputs`, the server, door, tailnet, join, look) | 6,313 lines | Stays, the door too: it is the way to the board from the phone |
| `src/lem/board/duties` (merge line, forge look, wakes, guard, queue, sync, cleanup, prune) | 1,760 lines | Stays |
| `skills/lem/assets` of the board (`board.css`, `board-app.js`, `board-icons.json`, `push.css`, `sw.js`) | about 351 KB | Stay, but `push.css` and `sw.js`, which go with Web Push |
| `pele.js`, the charts' renderer of the board and the site | 733 KB | Stays for the charts in a task's documents on the board (`tools/board-kit/charts.js`); the site draws its charts with Mermaid (step 9). **[his word]** "I'd rather use mermaid (on our site too)" |
| The `lem-ask` skill and its page | 2,467 lines | Goes. The rule that refuses a question with a missing part stays in `lem ask` |
| The pick by time (`auto_pick`) | about 1,000 lines of source and 970 of tests (the dialectic of 2026-12-03) | Parked: its code goes, a backlog item keeps the design |
| `src/lem/addons/inbox` | 2,048 lines | Stays and changes: it carries questions and the digest |

The server keeps what reaches across tasks: the merge line, the look at GitHub, the
wakes of a task's session, the cleanup of a landed task, and the relay of an Inbox reply to the
task's current session. **[test]** A reply in the Inbox stays in its thread when the session that
asked is gone: on 2026-12-03 no reply reached a live session of the same task in 7 minutes.

## 3. How a question reaches him

```mermaid
flowchart LR
  A["A task has a question"] --> B["Lem checks its parts"]
  B --> C{"Where is he?"}
  C -- "a live talk at the Mac" --> D["A Plannotator page over the task's session"]
  C -- "away, or the task works alone" --> E["The task's thread in the Inbox"]
  D --> F["His answer comes back as the command's output"]
  D --> G["He closes the page: the agent goes on in the chat"]
  E --> H["His reply wakes the task's session"]
```

- A question is written once, as markdown with `:::question` blocks. The page and the Inbox read
  the same blocks. **[his word]** ("This is what I want", on a test `annotate` page in the agterm
  overlay, 2026-12-03; the same text in the Inbox was not checked then.)
- The page opens over the task's session with no focus, and closes when he sends or closes it.
  A closed page tells the agent, which goes on in the chat and does not open the page again by
  itself. **[his word]**
- The page is `plannotator annotate FILE --gate --json`, shown in an agterm overlay at
  `http://127.0.0.1:PORT/`. **[test]** It needs no proxy and no Tailscale on the same Mac; only
  the Inbox sends a browser to `plannotator.localhost`, which agterm refuses over plain http.
- The page opens in a `--persistent` overlay, so Plannotator's first-visit choices, which it keeps
  as cookies of the page's host, stay for `127.0.0.1`: a page on another port showed no dialog
  again; a page on another host has its own, and a new "news" dialog of an update shows once.
  **[test]** (2026-12-05, Plannotator 0.29.18, agterm 0.44.1)
- On a second Mac the page starts with `--tailscale` and the overlay opens its https address.
  **[test]** Pictures of the Mac mini showed on the MacBook's page and in its Inbox.
- The task's session sends its own question to the Inbox, so that his reply comes back to it, and
  Plannotator's prompt hook and Lem agree. The server sends only what has no live session.
  **[decided]**
- Each page Lem opens runs with `PLANNOTATOR_SHARE=disabled`, never with `PLANNOTATOR_REMOTE=1`,
  and each document has a first heading of its own (Plannotator groups the versions of a document
  by its first heading and day). **[decided]**, from Plannotator's remote access guide and its
  Plan Diff guide.

Every page Lem opens is `plannotator annotate FILE --gate --json`, the interview's and the
criteria's too; Lem opens no `setup-goal` page. **[his word]** ("obvious choice A1", 2026-12-04,
in the interview of `questions-on-plannotator`.) An `annotate` page draws pictures and charts, takes
his notes on single lines, and runs on a second Mac with `--tailscale`. It gives his picks back
only as the part "Answers to your questions" of its feedback Markdown, so Lem reads that part with
a parser that fails loudly when its form changes. **[test]**

The criteria are where he pays close attention: "the criteria, 'my yes' - it the place where I
need to pay close attention, not the plan." **[his word]** Their page keeps Lem's content rule (one
case, numbered steps, the outcome Today and After, a chart) and may take the look and the HTML
mock screens of the skill `plannotator-visual-explainer`. That is a trial (step 9), not a default.

The plan stays the agents' work. The lead's plan keeps a chart of each flow it builds, under
`## How it works`, as `skills/lem/stages/plan.md` already says; "Both textual description with
structural flow diagrams helps Agents review the work after the implementation." **[his word]**

## 4. The Board

Lem's own board stays the monitor, and Lem makes no card on the Plannotator Board and reads none.
**[his word]** (2026-12-05, after "Maybe we should not abandon our lem board today?") No backlog
item becomes a card: "The board is a fragile part of integration and backlog is one of the signs
of that." **[his word]** The backlog stays files, which the Backlog view of Lem's board shows for
each checkout, and a task starts from an item in a session he types in.

What the talk read of the Plannotator Board (`plannotator inbox --help`, 0.29.18, and
`docs/agent-guides/inbox-notifications-and-agents.md` of backnotprop/plannotator at `v0.29.18`):

- It is the person's board. "The column says where the work stands, never whose move it is", and
  "A card can be dragged into Done and out of it like any lane".
- A move tells no agent: only Start, Send to an agent and Ask for an update send a message.
- An agent cannot move a card out of Backlog after the person put it there
  (`card_backlog_person_only`), nor restore a card the person cancelled
  (`card_dropped_by_person`). So a copy of Lem's state on that Board cannot be kept true.
- A card stays in the store of the machine that made it, and a backlog card starts nothing
  without a live session.

A row of Lem's board that waits links to the task's thread in the Inbox, as it does today.

## 5. The merge that comes to him

- The Inbox message of a merge holds the merge agent's review and the pictures of the task's
  `media/` folder, with Before and After pairs. **[his word]**
- When the merge is his (a careful change, a task that is not green, or his `branch.land`), the
  message also attaches a page from the pull request path of `plannotator-visual-explainer`: a
  short summary, the reason, a tour of the files, a map of the risk and where to look. On by
  default; a setting turns it off. It never runs for a merge the merge agent makes alone.
  **[his word]** ("I would like to try that (make it enabled by default with lem)")
- The docs name `plannotator review PR_URL` for his read of the diff. The candidate "Review" leaves
  `docs/backlog/add-ons-after-the-core.md`: Plannotator does it. **[his word]**

## 6. The messages that are not questions

- **The digest.** One Inbox message a week: what merged and why, from the tasks' merge reviews.
  Lem's server sends it, so cronn is not needed. **[his word]** The board's view of what merged
  stays beside it. Each machine's server sends its own digest, of the tasks that ran there, with
  the machine in its subject: two checkouts of one project give two messages with no task in
  both. **[decided]**
- **The night's proposals and the retro.** Each goes as one Inbox message with its file attached;
  his notes on the file come back. **[his word]** ("Looks good")
- **An update of Lem.** One Inbox message says it once, with the version it replaced. **[ruling]**

## 7. The steps

Each step is one or more Lem tasks, landed as any task of this repository. Each step removes what
it replaces, and its report gives the lines it removed. **[his word]** (2026-12-01, "remove dead
code with the plan"). The owner's standing word S1 holds: a release each time a part of this plan
is on `main` with a green full run.

1. **The rulings page.** One Plannotator page with each ruling that changes (part 8), today's
   words, the proposed words, and keep, change or remove. His answers go into
   `docs/rulings/rulings.md` in one commit. No builder starts before.
2. **The Plannotator port.** An adapter for `plannotator` (pages, the Inbox, cards) behind one
   port, with strict msgspec types for what it reads, so that a renamed key fails loudly. `lem
   doctor` checks Plannotator, its minimum version, the Inbox on, the Board on, and the
   visual-explainer skill where Claude Code reads it. Tests: a stand-in for the port at the unit
   level; a contract case that sends an answer to the page's own endpoint (`/api/feedback`,
   `/api/approve`, `/api/goal-setup/submit` in Plannotator's source); one browser case in which
   Playwright opens a real page, picks and sends; the night's full run runs them against the
   installed Plannotator.
3. **Questions on Plannotator.** Part 3. Removes the `lem-ask` page, the board's card pages, and
   huddle in a task, and the port's `setup-goal` pages (its interview and facts methods and their
   tests). Two cases the owner met on 2026-12-03 become criteria of this step, so that
   its tests hold them: an interview's question reaches the task's Inbox thread with its own words
   and options, never as the note "SLUG waits for the owner." with an empty answer box (today
   `src/lem/addons/inbox/body.py`, `common`, sends that note for the interview's hold); and the
   criteria read as Markdown there, as the task `criteria-read-well-in-inbox` makes them.
   It also removes the whole pick by time, since its waiter lives in the `lem-ask` page: its code
   and tests, the `undo` or `irreversible` line each card past his yes carried, and the `heard`
   stamp in Lem's home folder, whose one reader it was (`hooks/heard.py` and the touches of the
   prompt hook and the Inbox's replies). An old `[auto_pick]` table still loads for one release,
   and `lem doctor` says the pick by time is parked when it sets `on = true`. **[his word]** (his
   criteria of `questions-on-plannotator`, criterion 13, approved 2026-12-03 23:49 UTC)
4. **The Board.** Stopped on 2026-12-05: Lem's board stays (part 4). The task
   `board-on-plannotator` was dropped in its interview.
5. **The merge and the messages.** Parts 5 and 6. Removes Web Push: **[his word]** "I see no
   point in having Web Push there. Plannotator Inbox sends pushes already." (2026-12-05) The
   board's views of what merged and of the night stay.
6. **Go alone, and the count of waits.** The pick by time is parked: step 3 removed its code. A backlog item keeps its design. Lem
   counts the tasks that waited on a question past his yes, and how long; the count says when to
   build it again. **[his word]** (his pick "park", after a dialectic on 2026-12-03)
   In its place come his two words of round 3 of the rulings page: `go alone` (the task runs to a
   pull request that he reviews) and `go alone, plan only` (it stops after the plan), said at any
   point of a task. Both take the night's path (`lem criteria approve --alone`), whose refusal for
   his own request they lift; in the middle of a talk, each question left takes its recommended
   option and is logged with `lem decisions log --by lem`. The message of "plan only" opens with
   those guesses, then the criteria, the decisions and the plan. **[his word]** (2026-12-03)
7. **Size.** The parts both experts agreed on (`.lem/state/experts/2026-12-03-170115-should-lem-
   shrink-the-instruction-files/`): the stage-only parts of `skills/lem/SKILL.md` ("Where a task
   keeps its state", "The board") move to their stage files; `AGENTS.md` loses facts that code or
   tests hold; the rulings that record finished events go to him in one table. The rulings stay
   one list file. **[his word]**
8. **The sweep.** Stopped with step 4. One task removes what the changed plan leaves with no
   caller: the cards of the Plannotator port (`src/lem/ports/plannotator_cards.py`,
   `src/lem/adapters/plannotator_cards.py`) and the row of `lem doctor` that asks for the Board.
9. **Docs, the site and trials.** The landing page says in one line where each thing happens:
   "Plannotator is where you answer, Lem's board is where you look, and the terminal is where you
   talk." **[his word]** ("that should be on our landing page!", 2026-12-05) `docs/board.md` and `docs/phone.md` keep the board;
   `docs/when-lem-needs-you.md`, `docs/install.md` (Plannotator required, and one line on its
   daily ping and usage totals, which `DO_NOT_TRACK=1` turns off), a short part on a second
   machine (step 11), the README and the landing page, checked at phone widths before
   they are published. The site's charts move from Pele to Mermaid: Zensical draws a `mermaid`
   fence with one `custom_fences` line in `zensical.toml` (Zensical's docs, "Diagrams", read
   2026-12-03); the guide tests that check "every chart drawn by Pele" check Mermaid instead, and
   the browser level checks the charts at the phone widths, where Pele had scaling issues.
   **[untested]** Whether Zensical loads Mermaid from another host: the site's tests allow no
   request to another host, so the step vendors Mermaid or says why not. The trial of the criteria page with the visual explainer's look, on the next
   real task that changes a screen. A backlog item for an HTML report of what Lem learns.

10. **A task's thread holds its pull request.** Stopped on 2026-12-05: Grid is not used, since
    Lem's board stays the monitor; the thread needs no pull request for it. **[his word]** The task
    `task-thread-holds-its-pull-request` was dropped in its interview.
11. **A second machine.** Lem knows no machines: a task runs on the machine of the session that
    opened it, and he opens another machine as a remote window of agterm
    (`agtermctl window remote open`). **[his word]** "work happens where it start; and we start it
    from agterm window." One small task of a real project, started from a remote window of the Mac
    mini, is the trial: its session shows in that window, its question page shows on the MacBook,
    its thread reaches the phone with the MacBook's lid closed, and it lands. **[untested]**
    The same trial restarts the Mac mini with nobody at it, and shows whether a reply from his phone
    then reaches its task with no session to start Lem's server; when it does not, a login item on
    a worker starts the server. **[his word]** ("agree", 2026-12-05)

## 8. The rulings that change (step 1)

On 2026-12-05 he changed again the rows below that name the Board, the server's pages and its
door; `docs/rulings/rulings.md` holds the words in force.

| Ruling, by its first words | Proposed |
|---|---|
| "Lem is his one desk for work in a repository" | Lem is the way of work; Plannotator is the desk that shows it |
| "agterm, the mailbox chat and revmux stay required" | Plannotator, with its Inbox and Board, is required too |
| "Lem takes him as away only by his own settings" | The pick by time is parked; a count says when to build it again |
| "A session that Lem opens never takes the focus" | Keep; "Waits for you" leaves its words |
| "The monitor is required" | The Plannotator Board is the monitor: one card for each task |
| "Lem asks through its question page" | One markdown question; a Plannotator page at the Mac, the task's Inbox thread when away |
| "A page for the owner has the board's look" | Remove |
| "What reaches across tasks is the board server's" | Lem's server, which has no pages |
| "The board is a served app" | Remove |
| "The board's icons are a subset of Font Awesome Pro" | Remove: the icons leave with the board |
| "Tailscale is the way from his phone" | The Inbox, over his tailnet or Cloudflare Access; Lem's server has no door |
| "Stories, flowcharts and pictures, early" | Keep |
| "The board is a view" | Joins "The monitor is required" |
| "A newer install replaces the board server at once" | One Inbox message says it once |
| "Linear and GitHub Issues, and the local backlog stays local" | The live items show as Backlog cards, one way; his cancel sets `worth: no` |
| "The Done column shows the newest ended tasks" | The Plannotator Board shows Done for 7 days; the setting for how long a task's files stay remains |

Before the page goes out, the session searches the whole list for other bullets that name a part
of the board in other words.

## 9. Outside Lem, on his machines

- **Done on 2026-12-03.** `skillOverrides` on both Macs: `plannotator-review`,
  `plannotator-annotate` and `plannotator-last` are `user-invocable-only`, `plannotator` stays
  `off`. The Mac mini runs Lem 0.4.18 and Plannotator's Inbox 0.29.17. The agrev fix is on `main`
  of `pySilver/cc-tools` (`baa61b4`).
- **His file.** `~/.claude/rules/huddle.md` says that every question in agterm is a huddle page.
  It needs a line that keeps huddle out of a Lem task; the session changes it only on his word.
- **Kept out of Claude Code.** `plannotator-setup-goal` as a skill: it is a second process for
  the job of Lem's shape. Its pages are not used either (part 3). **[his word]**
- **Linked for Claude Code.** `plannotator-visual-explainer` is in `~/.agents/skills/`, and
  `~/.claude/skills/plannotator-visual-explainer` links it there. **[his word]** ("link", 2026-12-05)

## 10. Not tested

- A small HTML sample in an `annotate` page.
- What Lem's prompt hook sees of a Start message in a busy task session.
