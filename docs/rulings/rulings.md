# The owner's rulings

Each bullet below is a ruling of the owner in force. A ruling is reopened only by asking him.

A bullet is its rule in bold; where the rule alone could mislead, the words after it say how far it
reaches, and a quote is his words. A part marked "(the form is the session's)" is the maintaining
session's form of his ruling, open to him, and not his ruling. The parentheses at the end hold the
day he ruled it, or the days of the rulings a bullet joins. What a test or one place now holds is in
`docs/rulings/history.md`.

## What Lem is, and who it is for

- **Lem is for experienced developers, and every change is measured against that.** Its user is a
  senior developer with little attention to give, never a business reader: "Lem should not make
  simple things complicated". (2026-11-16)
- **For each agent or instruction Lem requires, ask what failure it prevents with the models
  in use today.** Compare real tasks with and without it. Measure elapsed time, tokens, defects,
  repair rounds and how often the owner has to step in. (2026-12-17)
- **What he names in the interview is a direction the plan follows**, a technology or options to
  review. (2026-11-16)
- **One Lem for one repository; across the repositories of the Mac, only the scan, the wait for
  the plan limit and the update of Lem on his confirm.** "lem should work per project and I want it
  also run a global cross-project (singleton) scan too". The wait holds the opens of every
  repository, reads their task sessions, and reads only the time and the model of the newest
  replies in all Claude Code transcripts. The update reaches each install of Lem's plugin on the
  Mac. (2026-11-14, 2026-11-19, 2026-12-05, 2026-12-07, 2026-12-11, 2026-12-13)
- **Lem knows no machines: a task runs on the machine of the session that opened it, and he opens
  another machine as a remote window of agterm.** "work happens where it start; and we start it
  from agterm window". No coordinator, no queue and no move of a task that runs; each machine has
  its own tasks, and they meet on GitHub. (2026-12-05, 2026-12-07)
- **Each seat of a task can run on its own agent and model, and agterm and Claude Code stay the
  default.** A project that names no seat keeps agterm and Claude Code: "Yes, but agterm stays
  the default". (2026-11-14, 2026-11-20, 2026-12-10)
- **Opinionated.** Out of scope: a peer-planning flow, a skill-activation hook, language-server
  plugins, output styles, clipboard helpers, a writing-style skill, a decision-brief skill: the
  ladder's story, case and cause already do its work.
  (2026-11-14, 2026-11-23, 2026-11-29, 2026-12-08)
- **The rules of an existing project stay where they are.** Lem reads `.claude/rules` and never
  moves or links a file of it; a move of the rules is a new decision of his ("For now").
  (2026-11-15)
- **Another program's settings stay where that program keeps them.** Lem never moves, links or
  reshapes `.revmux`; the learn stage may write a line there, and names what changed and why.
  (2026-11-14)
- **Three more commands are no commands of his, and one recipe of the agterm cookbook becomes
  required.** Lem calls `/lem ask` by itself; there is no `/lem annotate` and no `lem-backlog`
  skill: `/backlog` is a required recipe, not copied into Lem, and `/webrev` is neither required
  nor recommended. (2026-11-15, 2026-11-18, 2026-12-05)
- **Lem is an app and its skills, and may take two steps to set up.** "(app + skills) so be it".
  The skills stay a Claude Code or Codex plugin, and the correction hook comes with it.
  (2026-11-17, 2026-11-23)
- **The app ships as a Homebrew program from his own tap, built with uv from the release's lock
  file, and the plugin keeps its own update.** "maybe a homebrew with uv?". "A new release should
  not block the work of ongoing tasks": a live session on an older plugin goes on, and takes the
  new release at a reload or at its next phase; an older app refuses only the commands it lacks,
  with one line that names it and its update command; on a Mac that runs `main`, the two versions
  never stop a command. (2026-11-23, 2026-11-24, 2026-12-11, 2026-12-13)
- **Lem is his way of work in a repository, and its core is the path from a request to a merged
  pull request; he answers in Plannotator and looks at Lem's board.** A helper stays in the core
  when a step of the path uses it, and he can then call that step by hand. (2026-11-17 and
  2026-11-18, 2026-12-03, 2026-12-05)
- **No word of a Lem before is kept.** No older command word and no refusal of a settings key that
  went. **"The task runs on": an open task goes on when a new release of Lem comes.** "No stop.
  When a command cannot read a record, the task's own session repairs it and goes on."
  (2026-11-18, 2026-11-23, 2026-12-08)
- **The shipped skills are for the times he steps in.** (2026-11-16)

## What Lem needs on the machine

- **agterm, the mailbox chat, revmux, Plannotator, with its Inbox, and the skill
  plannotator-visual-explainer are required.**
  Lem does not run outside agterm. "If one decide to use opionated approach then Plannotator beign
  open become a requirement"; the skill is a "hard requirement for now". plannotator-tui is
  recommended, installed on a developer's yes only; agdoc goes: "I cant see it in lem usage now".
  (2026-11-14, 2026-11-15, 2026-11-17 and 2026-11-18, 2026-12-03, 2026-12-05, 2026-12-07)
- **Lem takes four things from Plannotator and no more: a question, a message, a page at the Mac,
  and his reply.** No card, no Grid, no routine and no Swarm: a narrow joint breaks less when
  Plannotator changes. His word: "okay". (2026-12-05)
- **cronn is optional, and Codex is highly recommended.** "optional, and /lem init asks only for the
  night or the retro": the machine check does not fail without cronn, `/lem init` checks it only
  after he wants one of them, and a scheduled job is still added only on his yes. (2026-11-18,
  2026-11-27)
- **Lem assumes auto mode**, in Claude Code and in Codex. (2026-11-18)
- **Lem uses the well-known open-source library for a job, and writes no copy of its own.** "I
  don't want to have our own implementation of things that are well known and available in
  opensource for ages". (2026-11-23)

## A request: its type, its track and its commands

- **What must not go wrong is named by topic, and an agent says whether a task is careful.** `/lem
  init` proposes the topics from the code, he adds his own, and an agent judges each task against
  them. (2026-11-15, 2026-11-18)
- **Lem tells the type of a request, asks when it is unclear, and a bug is investigated first.** The
  type is a Conventional Commits type or `question`, from the ask's words alone (the form is the
  session's). (2026-11-16)
- **The first line is where he corrects Lem's read of a request, and Lem asks early what is his,
  with its guess.** "This careful can be asked in initial interview with prediction": an interview
  first asks careful, the stop after the plan (stop after the plan when the request sets a design,
  else build) and a brainstorm first; a fast read asks its track and careful in one line; an
  autonomous task takes each guess but builds whatever the stop's guess is, with no brainstorm.
  (2026-11-18, 2026-12-07, 2026-12-08, 2026-12-11)
- **The two tracks are the fast track and the standard track.** A text for a person says "the fast
  track" and "the standard track"; "size" means files and changed lines only, and "full" means the
  review only. The records keep their words: `Size: small|full`, `--small`, `prompts/small.md`.
  (2026-11-18)
- **He learns nothing to use Lem: `/lem` and his own words reach each thing it does, and in doubt
  Lem asks once.** "Lem is unintrousive companion not my master." (2026-12-05)
- **A helper starts from plain words.** "lets braindstorm" starts the brainstorm, "interview me" the
  interview, and a model unsure which skill fits asks in the terminal with a suggestion.
  (2026-11-18, 2026-12-08)
- **A task order in his words stays.** A task also waits when his words put it after another task,
  as after X or when X lands; a lead never removes that order, and says so in its report when it
  sees no need for it. (2026-11-21)
- **An autonomous request whose order names a task Lem does not have does not open, and the
  terminal asks him which task it is.** (2026-12-10)
- **The rows `plan`, `build`, `read`, `set`, `status <task>`, `park`, `be-careful` and
  `standard-track` leave his table of `/lem`, and so do the task picker and the words to see a
  ticket, set a seat, list the joined computers and stop the board's server.**
  "Little QA session is more natural than remembering the commands": the board shows one task, and
  a file holds a seat. Words that fit a command and name no task, or fit two rows, get one line
  with Lem's guess first; in a task's session, "its obvious that the task is implied".
  (2026-12-05, 2026-12-07)

## The interview, the criteria and the personas

- **In an interview, when each acceptance criterion names only the developer, Lem starts no
  personas' read and asks no question ("No read and no question").** His criteria page says so
  in one line, and he can ask for the read there; a criterion that names anyone else, a complete
  ticket, a task of the night and an autonomous task get the read. (2026-12-02, 2026-12-05,
  2026-12-07)
- **Every project of Lem has personas, and a panel asks the project's own.** `/lem init` ends with a
  cast of two or more people who would notice different things; without one the setup is not
  finished, and no generic cast stands in. (2026-11-15)
- **One approved line of a task is an acceptance criterion.** Every text a person reads, and the
  names of the script, the files and the events, say criterion and criteria; none says story.
  (2026-11-17)
- **A complete ticket that someone else wrote needs his yes to its criteria, and no interview.** His
  yes comes on one page after the personas' read, and Lem scans no ticket for an attack; a request
  he wrote himself runs with no touch. (2026-11-17)
- **Most requests have an interview and his check of the acceptance criteria, and the pull request
  says green or not green first, after the line that says a task ran without him from its start.**
  (2026-11-16, 2026-12-07)
- **The interview is a meeting on what the thing is, whether it is needed, why, for whom, what it
  affects, and the real load it must hold.** "Treat it like a meeting that we used to have before
  AI"; the load is asked in numbers, "predictable real requirements (traffic or number of db
  rows)", and kept with the criteria he approves. (2026-12-01)
- **Before his yes, agents grill the acceptance criteria against the code for obstacles, and
  nobody plans before his yes.** "some grilling step that checks for obstacles for what we want
  to build before the actual plan", by two models when two are there; the obstacles go on his one
  page, and of the questions that still come back after the plan he said "that’s the price".
  (2026-12-02)
- **His criteria page gives the code check in one line, "Reachable as written" or each obstacle
  that stops a criterion with its card of two ways round, and the rest stays in its closed fold.**
  "I just need to know if my criterias are realistic and reachable". The session that asks him
  writes the line from the two answers, with no new agent. (2026-12-08)
- **After he changes the criteria, he approves the changed criteria again, also when the change
  follows his own pick.** The second question shows him the final words and what his pick costs;
  no pick of his stands in for that yes. (2026-12-02, 2026-12-05, 2026-12-07)
- **After his answer to a breaker changes a criterion, he approves it on one small page: that
  criterion before and after, and one Yes or No.** (2026-12-06)
- **The criteria's explainer tells what the task builds and why, with each criterion a step of
  that story; in `criteria.md`, an if-then criterion has its flowchart and a complex one its step
  story.** "Most complex criteria deserves rubber duck step-by-step stories with flow charts to make
  sure there is no ambiguoty or misinterpretation"; "criteria is natual building block of the whole
  story". Where each goes is his pick: "In criteria.md, the story in the explainer". (2026-12-11,
  2026-12-12)
- **The personas read first, and their confusion may change the design.** (2026-11-16)
- **When the personas flag a criterion and give a rewrite that keeps its rule, the rewrite is
  taken.** His criteria page shows the rewrite marked as changed, with the original one line under
  it. (2026-11-22, 2026-12-06)

## The plan, the build and the tests

- **Each task of a plan gets a fresh builder.** No threshold decides it. (2026-11-14)
- **On the standard track a tester, `lem-tester`, writes the tests, and a builder writes code
  only.** "Standard track only": the fast track's one builder writes its test by the tester's rules.
  The plan marks each code task "tests first" or "tests after", with its reason. The tester starts
  at most twice a task; in the build a refused test gets "one more run to repair it, then the stop".
  (2026-12-08, 2026-12-10)
- **"A test only for a break worth catching": in every project, a criterion gets a test only when
  its change could break silently one of the project's topics or a compatibility rule its
  `AGENTS.md` names (in Lem, the two-release rule), or when it is the one journey of a main path; a
  bug fix gets one only when its bug was silent and broke a topic or such a rule; a new test comes
  only for a break that no test on the base catches, and a criterion whose break one catches says
  `- no test: caught by NAME ...`, which the review replays; each other criterion says `- no test:
  REASON`, and a fix's pull request says in one line which of the two its bug broke, or why it has
  none.** "This should be a rule from now on". Similar cases share one table test whose rows go one at a
  time; a new test out of reach is a finding the repair deletes, still green. Each level of Lem's
  own suite prints its time against a time budget, and one over it fails nothing.
  (2026-12-11, 2026-12-12, 2026-12-18)
- **A docstring that Lem writes or edits says what the code does and why, in at most 15 lines for
  a module and 5 for a function or a class, and names no plan, no decision number and no date of a
  decision.** "Module 15, other 5". Lem leaves alone a docstring it does not otherwise change. In
  Lem's own repository the gates level fails a branch that adds one over its cap or makes one
  longer; one too long before the gate came stays until someone cuts it. (2026-12-18)
- **Lem's own suite holds at most a budget of test functions, from 1,176: anyone lowers it, and it
  goes up only on his word.** "Only your word". The gates level fails a branch over it; the branch
  removes tests that the rules of a test give no place, one line per file under `## The bar`, or
  waits for him. A repository that adopts Lem gets no such budget. (2026-12-18)
- **On the standard track a writer, `lem-writer`, writes the documents, and a builder writes
  none.** "a writer on the standard track when the change reaches the docs": the plan's
  documentation task, last, goes to it, by the project's own docs rules; the fast track's one
  builder writes its docs by the writer's rules. (2026-12-08)
- **The plan talk is a pair in a companion that closes after it, and it can stop a task.** One plan,
  one reviewer and a closed list, "Not task by task", in a companion of the task's session; the
  ladder decides its choices, and it stops a task only by the circuit breaker. (2026-11-16,
  2026-11-17 and 2026-11-18)
- **A landing runs the fast levels and the task's own journey and browser case files; the full
  level runs on `main` each night, on his Mac, and he gets its last line.** So the night finds a
  break of the journeys and the browser cases between two releases, and a red night names the
  commits since the last green one. (2026-11-30, 2026-12-08)
- **GitHub runs the landing level on each pull request of Lem's repository as a measure and blocks
  nothing, no workflow subscribes to GitHub's `push` event, and the Mac's run stays the check of a
  landing.** "Shadow CI now, as a measure only": no rule of a branch requires the run, and a push
  to an open pull request starts it as an event of the pull request. (2026-11-17, 2026-12-01)
- **Each line of `tests/unit/texts/word_limits.toml` is a soft limit: the test fails a text for its
  length only past two times its line, and the texts for agents together only past two times their
  `total`.**
  "those limits should be treated as soft limits, not hard. If hard is still recommended, lets put
  it x2 soft word limits." The landing level's last line names a changed text past its line, and a
  line goes up only on his word (the form is the session's). (2026-12-07)
- **A check of Lem's repository that fails is never run again in order to pass: its cause is found
  and fixed, or the case is deleted with the reason written where it was.** The reason is a comment
  at the case's place, and the commit that deletes the case names it too. A run that only
  reproduces the failure, or follows a repair of the machine the failure names, is no such rerun.
  (2026-12-07)
- **wemake stays: "The limit of 7 members and of 12 imports for a module goes. All other rules
  stay."** `.flake8` holds the bound that replaces them, the session's pick, within his limit:
  "Typically in python projects its not expected to have thousands of small files as well as its
  not expected to have long large files that are hard to digest by human or by AI Agent."
  (2026-12-08)

## A decision without him: the ladder, the experts and the breaker

- **The owner learns at the end what was decided for him, each with a short why.** The report holds
  those lines itself. (2026-11-14)
- **In doubt, a decision climbs a ladder of opinions, and a count decides, not a model.** The lead,
  the personas, the dialectic, then the experts, and each level logs whether it changed the pick; a
  builder's question about the outcome goes to the personas, not to the reviewer. (2026-11-14,
  2026-11-17 and 2026-11-18)
- **The question gate stays, hidden, and may decide.** It has no command of his, and a decision it
  takes lands in `decisions.md` at the pull request. (2026-11-17 and 2026-11-18)
- **The build asks him nothing, the ladder always decides, and a setting of the project says whether
  experts of one lab settle a decision.** It asks the personas first; a pick past them is logged
  with its story and is not green unless experts of two model families chose it, or of one lab, one
  alone too, where `branch.one_lab` allows it: "It should be configurable". (2026-11-16, 2026-11-20,
  2026-12-01, 2026-12-02)
- **A circuit breaker stops a task, with a document, and the review's stop after three rounds in a
  row with a must-fix is the one other stop of a task.** A breaker's two causes: a next step a later
  "no" cannot reverse, or no option that keeps the rule of an approved criterion; "An overrun stops
  nothing". A breaker writes `held`; a machine failure is `blocked` (`docs/rulings/history.md`).
  (2026-11-20, 2026-12-07)
- **A breaker asks help, start again or drop, and his start again, there or in his own words at any
  point before the merge, ends the task and opens it anew from the base with what it learned.** The
  old branch's tip stays under a tag on his Mac, and the new interview reads what the first attempt
  learned before its first question. (2026-12-14)

## The review, the pull request and the merge

- **A review comes before the merge, and a task ends as a pull request.** No plan argued question by
  question, and no review of every task of a usual request. (2026-11-16)
- **Lem's agents file a defect outside the task as a `worth: later` item only when it happens today
  and is one of the "real issues that confuse my users, break contracts, damage data or cost
  money", or when he said it is worth an item; one under that bar gets no file, only a line with
  its reason under "Seen, not filed" in the task's details, and is judged again when it comes
  back.** Jev still raises one over the bar to a `worth: later` item. Cheap is only text that does
  not run and a check's finding its rerun shows fixed, which an agent at work on the branch fixes in
  a commit that names it; a refactor or a removal of unused code outside the task is an item.
  (2026-11-22, 2026-11-23, 2026-12-13)
- **The third review round in a row that leaves a must-fix, across the landing's start-overs (the
  form is the session's), stops the task until the owner answers: repair once more, merge with the
  findings filed, or drop.** Nothing answers for him, also in an autonomous task (the form is the
  session's). A merge files each open must-fix as a backlog item and is not green (the form is the
  session's); a drop leaves the pull request open for him to close (the form is the session's).
  (2026-12-07)
- **The review is routed by an agent that knows what each profile is for.** It picks the profiles
  from the diff, "So documentation does not trigger security or architecture checks"; no code and no
  list of words routes, and `land.py` holds only the floor. (2026-11-16)
- **Landings run in parallel, and a counted place decides when checks and a task's test runs start;
  the load does not.** Landing, sync and polish checks share one `[load] slots` count.
  `[checks] tests` (`lem fence`, `lem serial`) have their own. Merges go one at a time.
  (2026-11-20, 2026-11-22, 2026-11-30, 2026-12-01, 2026-12-12)
- **A test run that an agent starts gets a time limit of 30 minutes, "as a test level", then it
  ends, counts as failed and frees its place.** Lem stops each process the run started; a run
  inside Lem's own checks has no limit of its own. (2026-12-10)
- **A fresh merge agent reads every proposed task, the fast track too, and merges it or calls him:
  one that is not green calls him, unless his Merge at the review's stop approved each of its
  reasons, and a careful topic alone does not.**
  A careful change keeps the full review and calls him only for his eye, a criterion to change or a
  change he never asked for; a builder closes a gap; he reads what merged. `seats.merger` comes
  from the repository, else `~/.config/lem/settings.toml`. (2026-11-20, 2026-11-30, 2026-12-01,
  2026-12-10)
- **`branch.land` stays the switch: `"owner"` in the project's file or in a developer's own makes
  each merge his, and his word "I review this one" makes one task's merge his.** (2026-12-01)
- **An autonomous task is never merged by an agent: he reviews its pull request.** His one
  exception is his "Merge with the findings filed" at the review's stop, which merges it in his
  name, as the merge agent's bullet above says. (2026-12-01, 2026-12-03, 2026-12-07, 2026-12-10)
- **GitHub pull requests are the one way to land.** The button on GitHub and `/lem land` are the
  same merge, a task's branch is never merged by hand, and a merge asks no prompt. (2026-11-17,
  2026-11-18, 2026-11-20)
- **The approval stands through a moved base and a conflict, and before an approved task merges on
  a moved base the checks run on the task rebased onto that base, in a run that keeps the front of
  the merge line until it ends, one approved task at a time in the order of the approvals.**
  A task red on its rebase leaves the line and comes back after a builder's fix. A task whose
  conflict a builder repairs gives up the front, and comes back before each task approved after it.
  Its session calls the owner only when the fix needs a criterion to change or a breaker applies. A
  task whose checks ran on the current base merges first only while no such run holds the front.
  The board server records how many approved tasks wait at each merge. (2026-11-25, 2026-11-30,
  2026-12-01, 2026-12-12)
- **A merge that is the owner's stays his when origin's base moves: his row and his Inbox question
  stay, and no fresh read of the merge agent runs for it.** (2026-12-03, 2026-12-05)
- **"A page with no code": his merge page gives each criterion with what proves it, each decision
  taken for him and what is still open, with the files in one closed fold.** A code finding reaches
  him as what a person would meet, and the merge agent stays his reader of the code; on a second
  look, what changed since his last look comes first. (2026-12-08)
- **His merge page is formatting first: the verdict, green or not green with its reasons, the
  checks, each criterion with its proof, each decision, Today and After, and what is open.**
  "Merge report is easier to read when nicely formatted but its probably mostly formatting heavy
  and less media heavy." A flowchart only when the change alters the steps of a run, a screenshot
  only when a person sees the change; "the merge report" is his pick "The pull request's page".
  (2026-12-11, 2026-12-12)
- **A merge page that asks him to merge ends with "Check your read", an optional quiz of one to
  three questions in a closed fold, each answer in a fold of its own, which Lem never records and
  never waits on.** The merge agent writes them in its review: each question asks what the title
  does not say, and each answer says what the change does for a person, with no path or name of
  code. A merge the merge agent makes, and a change with nothing to ask, get none. (2026-12-07,
  2026-12-08)
- **A larger feature is a branch of its own, kept in sync with the base: Lem proposes the parts of a
  large ask, his yes runs them, and each part lands there by its own pull request and ticks its box
  on the issue or the ticket.** "its NOT MY JOB how to handle the development. It's for Lem to
  properly split". No feature flags and no other machinery: one pull request takes the branch to the
  base at the end, so that "throw away whole thing easily if we decide we don't like it" holds.
  (2026-11-25, 2026-12-07)
- **A review finding blocks the pull request only as a must-fix: it breaks an approved criterion,
  reaches one of the project's topics, or is a defect a person meets in the normal use of the
  change.** "Only what a person meets", "yes, thats must-fix". A weaker test with no reason that
  holds, one that does not prove its criterion, or a confirmed secret is a must-fix in every round.
  Outside the repair, only the fix, a criterion, a topic, such a test or a secret blocks.
  (2026-12-08, 2026-12-10)

## A task's session, and whether he is there

- **A task runs with him, or autonomously from its open, and no word in its middle moves it.**
  Only the exact key `--auto` on `/lem new` makes a task autonomous, and a night's task is one:
  "Not "in the middle of execution" not at any point." Its session decides ordinary questions.
  "for night task we expect user to do a PR review manually". (2026-12-07)
- **Each task lives in a session of its own from its build to its merge, and there is no Lem
  session; its shape runs where he typed `/lem new` or in a new session, by his answer to one
  question.** (2026-11-19, 2026-11-20, 2026-12-01, 2026-12-11)
- **Lem sets no number for a session's compaction: the agent compacts it at its own number.**
  "Lets not be smarter than model providers here". (2026-12-07)
- **A step that destroys something while the build runs waits for him, also in an autonomous
  task.** "destructive during the plan execution", not what a merge would cause later.
  (2026-12-01, 2026-12-03, 2026-12-07)
- **A question that waits for him stops only the work that needs its answer.** "my lack of
  response should not stop the plan": the agent that asks names the work that waits and goes on
  with the rest; a breaker still stops its task, and a hold keeps its task. (2026-12-01)
- **A session that Lem opens never takes the focus, also when it asks him a question.** Only his own
  act selects a session (his click in agterm or on the board); one that waits for him shows it by
  its mark in the sidebar and its row on the board.
  (2026-11-23, 2026-12-03, 2026-12-05, 2026-12-07)

## The board and the pages for him

- **Lem's board is the monitor, and it is a view: one row for each task and one for each line of
  an open that waits for him, and no form and no button answers, starts or merges; one button
  installs a newer release of Lem on his confirm.** A task's row links to the task's session at
  the Mac and its thread in the Inbox on the phone; a line's row links to the session that asks it
  at the Mac, and on the phone reads that the line waits in that session at the Mac. Lem makes no
  card on the Plannotator Board and reads none: a move there tells no agent, and "The board is a
  fragile part of integration". (2026-11-14, 2026-12-01, 2026-12-05, 2026-12-13)
- **A question of a task has one place, and the moment decides it. In a talk he is in: one simple
  question is a line in the terminal of that session, the criteria for his yes are one Plannotator
  page over that session, and several questions with context are the task's thread in the Inbox,
  shown alone over that session. In each other case it is the task's thread in the Inbox. The lines
  and the criteria that wait in a talk move there once when the Mac the task runs on is idle and no
  other Mac shows its session, and nothing moves back.** No question goes to two places: "messages
  going to both ways in case I suddenly leave the computer. That's madness." And: "Being away from
  computer and away from agterm are two different things." (2026-11-15, 2026-12-01, 2026-12-05,
  2026-12-07, 2026-12-10)
- **What reaches across tasks is Lem's server; a task's session closes itself after its
  landing.** The server runs `lem land merged` and a landed task's cleanup, wakes a task's
  session and brings it his Inbox reply; it never types into a session, selects one without his
  click, closes one or decides. (2026-11-21, 2026-12-01, 2026-12-03, 2026-12-05)
- **He answers from his phone in the Plannotator Inbox, over his tailnet or Cloudflare Access; he
  looks at the board through its door on his tailnet; and nothing supervises Lem's server.** Only
  his tailscale login gets in, never through Funnel, and Tailscale is not required. The
  SessionStart hook starts the server, no login item. (2026-11-20, 2026-12-03, 2026-12-05)
- **On a worker, a machine where nobody sits, a login item starts Lem's server, once one test shows
  that a reply from his phone reaches no task after a restart.** His word: "agree". (2026-12-05)
- **The phone is for his decisions and a look at the board; Lem builds no chat and no terminal for
  it.** "yes, and some overview of the state (lem board) via tailscale." (2026-12-05)
- **The board is a served app**, Hotwire, rendered on the server, with no database: "I agree that
  sqlite for now might be too much." (2026-11-20, 2026-12-05)
- **The board's icons are a subset of Font Awesome Pro, in the repository, under his license.**
  `board-icons.json` stays as `tools/board-kit` builds it from his Pro download, and no agent
  reopens this. (2026-11-21, 2026-12-05)
- **The board sends no push to his phone: the Plannotator Inbox does.** "I see no point in having
  Web Push there. Plannotator Inbox sends pushes already." (2026-12-05)
- **A page that needs his read is a short, beautiful explainer with charts, made with
  plannotator-visual-explainer at the criteria, a changed criterion, a breaker and each pull
  request, and nowhere else unless he asks, and kept in the task with its Markdown for agents
  inside until the task goes after `state.keep_days`.** "Walls of text are boring and causes blind accepts"; "Every stage where my approval is
  needed - I want visual explaination to be used". The board shows a task's one current page (a
  decision's that waits for him, else a landed task's page of its merged commit, else the newest,
  labeled "last proposal" while a new round runs) and keeps the others in an "Earlier pages" fold;
  it shows a page "comfortably expanded to a whole board" and copies its path. (2026-12-05,
  2026-12-06, 2026-12-07, 2026-12-11, 2026-12-13)
- **A question page goes with no explainer: the interview's, the brainstorm's and each question in
  his Inbox; he asks for one when he wants it.** "Let's drop explainers from question pages. During
  the interview I can always ask for explainer myself. Same for brainstorm." His pick "Every
  question page" takes in the questions after his yes. (2026-12-11, 2026-12-12)
- **A plan he asked to read waits with no explainer.** "No explainer for plan then. This type of
  document is kinda weird to visualize." (2026-12-11)
- **Stories, flowcharts and pictures, early.** Rich media and step-by-step stories in markdown,
  produced early, "for example after acceptance crierions are settled". (2026-11-20)
- **A page that asks his yes to the criteria of an outcome a person sees shows the mockup he
  approved, else a sketch of it with made-up data, marked as a sketch, two when the layout is still
  open; neither is ever evidence of the change.** The mockup comes first, on his yes to "A mockup
  first?" among the interview's first questions: his notes on each version give the next, until
  his "it is right" or "cancel the task", and the criteria are written from it. "Yep, we try
  iteratively to find a mockup that satisfy me." (2026-12-07, 2026-12-14)
- **A newer install replaces Lem's server, and on a Mac with a switch the install the switch
  names replaces it, once the server's merges end, with no note of its own:** the report of the
  session that made the release tells him. (2026-11-27, 2026-12-03, 2026-12-11)

## The settings, the seats and the tracker

- **Linear and GitHub Issues (`[tracker] kind`); the backlog stays files in the repository, which
  Lem's board shows.** Lem reads a ticket into a task, moves it and comments it, and runs nothing on
  a far service: "I want to read the ticket and move it". A task starts from an item in a session
  he types in, and Lem makes no ticket and no card from an item unless he asks. (2026-11-17,
  2026-12-03, 2026-12-05)
- **No setting counts the tasks that run; a night works one item, or the N of `/lem night N` one
  after another, and opens nothing while another task builds.** No key limits the tasks that run,
  and nothing stops a task he starts. A night: "one a time"; while another task builds, "no point to
  start a new task then". (2026-11-18, 2026-12-07)
- **The Done column shows the newest ended tasks, and one setting says how long an ended task's
  files stay.** "keep `last N` done items"; one machine may set its own number in its
  `.lem/settings.local.toml`, not in `machine.toml`. (2026-11-21, 2026-12-05)
- **A task's folder keeps a file only when a later step of Lem reads it.** "Artifacts in general
  should be thinner unless its proven value for other Agents and processes". (2026-12-13)
- **An ended task goes whole after `state.keep_days`, its folder and its lines in `settled.jsonl`
  and `merge-line.jsonl`, unless a live step still needs it.** "We will wipe whole tasks history
  after `state.keep_days`. It's not an issue tracker". A live step: a feature that has not ended,
  a task, or a drop its breaker can still resume, that waits for it, the red base it repairs, a
  resumed task that goes on from its drop, and a worktree that git still lists. (2026-12-13)
- **`[tracker]` has one key**, `kind`: the team comes from the ticket's id, the agent reads the
  team's statuses by their type, and a connection that fails points to Linear's MCP help page.
  (2026-11-18, 2026-11-19)
- **A project's rulings are one list file, one bullet for each ruling under the heading of its
  group.** It holds for every project, as for Lem's own list: `paths.rulings` names the file, and
  no setting names a file for each ruling. (2026-11-22)
- **Every builder runs on the model and effort of its seat, Opus at high here, with no cheaper
  model and no lower effort for a simple build.** "There is no point to use `opus:medium` even for
  fast tasks ... I want to stick to `opus:high` as defined in settings". (2026-12-11)

## The README, the guides and the logo

- **The logo is the owner's pick** ("The Line in the Field"), the animated scene with a signal from
  Lem's hands to its four agents' red eyes, a living sky in each theme, the same in the README and
  the page. Change it only on his word; the night palette of its dark-theme version is his pick too.
  (2026-11-14, 2026-11-21, 2026-11-23)
- **The README is in ASD-STE100 Simplified Technical English**, easy for a reader who is not a
  native speaker: one topic in a sentence, 20 words at most in an instruction and 25 in a
  description, the active voice, no word only Lem uses as a noun ("ask"). (2026-11-14, 2026-11-17)
- **A guide of `docs/` aims at under 800 words, or a bit more when needed.** The 800 is no hard
  rule: "We are not the army here". (2026-11-22)
- **Each guide page has a soft word line in `[guides]` of `tests/unit/texts/word_limits.toml`: the
  check fails a page only past two times its line and the guides together only past two times
  their `total`, and a line or the total goes up only on his word.** A page's line is 800 words,
  or its count when the table was written if that is higher, and a new page takes its line the
  same way (the form is the session's). (2026-12-14)
- **The skill files keep their own voice.** (2026-11-14)
- **An example in the README that no run produced says that it is an illustration**, and a picture
  of demo data says so in its caption. (2026-11-14)
- **The README and the docs do not report what ran.** No "proven", no "not run yet", no date of a
  run in a text for a reader; the README shows the interaction in a short form or a small flowchart,
  and links to no run. The landing page may add Lem's own pull requests: "telling the story how
  lem builds lem is also cool, we can mix it". (2026-11-17, 2026-11-18, 2026-12-13)
- **No history and no reasons in a text for a reader.** `README.md` and `docs/` say what is, never
  what was or why it changed. The rulings list and its history keep days and his words, for the
  agents that change Lem: that reading is the session's, and open to him. (2026-11-17)
- **Lem's docs do not speak for another tool.** Of `.revmux/` in the removal steps: "its not our
  tool". (2026-11-17)
- **The docs and the landing page have one switch of light, dark and system, with system the
  default, and one pick holds on both.** "site should have the same switch (light | dark | system)
  with `system` as default". The board has no switch: in agterm, the selected theme's own colors,
  light or dark; on the phone and in a browser, Lem's own palette, light or dark by the system.
  (2026-11-27, 2026-12-05)
- **A release publishes the site.** After the tag, the release starts
  `.github/workflows/pages.yml`; a release by hand looks at the published site in the session that
  made it, and the night's release leaves that look to the owner. (2026-11-29, 2026-12-13)

## The lessons, the correction queue, the naps, the night and the free hour

- **The free hour searches and proposes, and makes no branch.** What it finds is a proposal in the
  night's file, and the scheduled retro takes no free hour: "Those proposals should go through
  reviewer Agent and eventually my “yes” first". (2026-11-23)
- **A project that uses Lem gets Lem's improvements only through the agreed paths.** A proposal of
  the night, the retro or the scan across repositories, the reviewer's read, his Keep on its
  question in the review of its place, the backlog item his Keep writes and that he starts as a
  task, and its pull request. (2026-11-23, 2026-12-07, 2026-12-13)
- **After a night, a retro or a scan, the owner has at most one review to answer for each place,
  with at most 5 keep-or-drop questions.** One for each repository and one for the scan in Lem's
  home folder; a judge decides before him, a review that would not change sends nothing, a retro
  still sends its count, and nothing is on the Backlog before his Keep. (2026-12-13)
- **Lem naps, and the naps are Lem's look back over its own memory.** An optional part, after his
  own nap brief, and the retro reads its waking note. (2026-11-17, 2026-11-21)
- **The lessons, the retro and Jev stay; a night that builds a backlog item ends as a pull request;
  naps are not shown.** A night writes the criteria itself, builds, and opens a pull request that
  says "not green: you did not approve the criteria", which he approved: "Yes this is what I want".
  The night of Lem's own repository makes no branch and writes proposals. (2026-11-17, 2026-11-18
  and 2026-11-23)
- **Lem is released nightly and by hand with `scripts/release.py`: the night of Lem's own
  repository releases after a green full run on `main`, and that release is the one push a night
  makes.** "we can release
  nightly and by hand. If nightly turns out to be unstable we will revert the process to manual".
  (2026-12-13)
- **The correction queue's switch is the machine's alone, `collect` under `[corrections]` of
  `~/.config/lem/machine.toml`, and the hook works only on its yes.** It holds in every repository
  on that machine, and a repository's file may not hold it: "Looks like this settings `corrections`
  belongs on a machine level only". (2026-11-23)
- **The retro reads this repository's task transcripts since the last retro, and the owner's words
  from each channel: typed words, Plannotator notes, Inbox replies and question pages.** "It
  should". The retro stays in its repository; the read across repositories is the scan's alone.
  (2026-12-07)
- **The scan across repositories files a finding only when it comes back, as one proposal for its
  cause, and keeps the rest in its report.** Comes back: in two tasks or more, or in two
  repositories or more (the form is the session's). The proposal goes to the repository that owns
  the cause, and what the scan does not file stays in Lem's home folder, with no backlog file.
  (2026-12-07)

## Choices of the maintaining session

None of these is his ruling: each is a choice of the session that maintains Lem, and each is open to
him.

- **Lem is a companion, not a gate.** Lem owns its pushes, merges, rewrites and deletions, the truth
  of its words and the path to a pull request; any other failure gets one honest sentence at most,
  and a new mechanism names the act of Lem's that does harm without it. (decided 2026-11-17)
- **Whether a change is careful is inferred from what the owner said must not go wrong, never
  matched from a list of paths.** The ask, the plan and the review of the diff each judge a change
  against `flow.topics`, careful in doubt; the topics come from the main checkout, so a branch
  cannot lift them. (decided 2026-11-16)
- **No project's session edits Lem.** A lesson about a step of Lem is one line in the project's own
  lessons file that opens with the stage's name; in Lem's own repository a stage file is a project
  file, and its edit is a task. (decided 2026-11-17)
- **The mode and the ladder are built in the smaller of two designs.** The ladder is one stage text
  the lead applies; the script checks two persona votes or more for the option taken, and reads
  the experts' answers from their record, until a run shows a lead that records a level wrongly.
  (decided 2026-11-18, 2026-12-02)
- **An ask waits for another task when it needs that task's result, not when it names the same
  code.** Two asks that only name the same file or function each start at once, each in a worktree
  of its own. It also waits when his words put it after another task ("A task order in his words
  stays"). (decided 2026-11-17)
- **A task that ended stays ended.** No state moves a task out of `landed`, `answered` or `dropped`,
  and new work on an ended task is a new ask. (decided 2026-11-17)
- **The copied talk stays in Lem's untracked state folder and never reaches git or a pull request.**
  (decided 2026-11-19)
- **Lem lands Lem by a rule, not by machinery.** No copy of the scripts runs a landing, and no step
  is added for it. (decided 2026-11-16)
