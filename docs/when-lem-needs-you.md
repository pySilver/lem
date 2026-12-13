# When Lem needs you

## Three points

A task usually needs you at three points:

1. **The shape**, on the standard track: an interview if needed, and your yes to the acceptance
   criteria when [the task needs it](flow.md#the-standard-track). The first questions of the
   interview ask if the task is careful, if it stops after the plan, and if a
   [brainstorm](flow.md#the-brainstorm) comes first, each with Lem's guess.
2. **A stop**: a [circuit breaker](#the-circuit-breaker) stops a task and leaves a document for
   you, or [the review's stop](#the-reviews-stop) asks you how to continue.
3. **A pull request that the merge agent calls you for**: you read its review, and merge.

[How a task asks you](#how-a-task-asks-you) gives the place of each question, and the
[board](board.md#where-you-answer) shows it. The build asks you nothing. A task that you open with
`--auto` [runs without you](#an-autonomous-task) up to its pull request. A task can also need you
at other times:

- On the fast track, one line asks you before the builder starts: go, the standard track, or
  careful ([The fast track](flow.md#the-fast-track)). For a ticket that another person wrote, the
  same line asks your yes to its one criterion.
- A plan waits for your read when you asked for the plan only: `/lem <request>, plan only`. It
  also waits when you keep Lem's guess "Stop after the plan" in the interview. Lem guesses so when
  your request sets a design ([The standard track](flow.md#the-standard-track)).
  [A plan to read](#a-plan-to-read) tells how you answer.
- When the session of a task does no work for 45 minutes, the board server sends it the message
  `lem: <task> status`. When the session still does no work 10 minutes later, the server opens
  one fresh session beside it. The fresh session reads the state of the task and continues the
  work. The server does this only when it can read the work of the session. When it cannot, it
  opens no session, and the task waits for you as "no work seen". Look at the session in agterm
  first, because it can still work. When the fresh session also does no work for 55 minutes, the
  task waits for you as "session stopped". The server opens no second fresh session. A click on
  the row on the board opens a fresh session.
- When the session of a task stops at the usage limit of your Claude plan, it does not wait for
  you. The server sends it no `status` message and opens no fresh session. The task waits in its
  own session, and the server tries it again
  ([The plan limit](board.md#the-plan-limit)). While a session waits, the server opens no fresh
  session for any task. A click on a row still opens one.
- A step of an open pull request, or of the cleanup after a merge, can be due with no work on
  it in the session. For a step of an open pull request that is free to run, the board server
  first sends the session one message ([The server](board.md#the-server)). When the step still
  does not move, after 45 minutes the task waits for you with the name of the step, when it has no
  other row. With the Inbox on, the row goes there as a note. Go to the
  session from the row, and tell it to go on.
- A task is blocked when a tool or the computer fails, or when its session cannot repair a record
  that a new release cannot read ([A task of an older release](update.md#a-task-of-an-older-release)).
- A task waits for a release of Lem when the lines that Lem writes make the text of its pull
  request too long for GitHub. It also waits when its next step needs a command that only the
  newer plugin of its session has, and Lem's app is older
  ([A live task at an update](update.md#a-live-task-at-an-update)). Its row names
  `brew upgrade pySilver/tap/lem`. The task does no step until a newer Lem runs on your Mac. Then
  the board server tells the session of the task, and the session does the step again. To stop
  the task before that, type `/lem drop <task>`.
- A task waits for your step when only you can correct a problem: Lem cannot move the reviews
  folder of the task, or git fails in the check of the criteria. The row tells you the step. Do
  the step, then type "go on" in the session of the task.
- While a task waits for a release or for your step, "Waits for you" shows it. With the Inbox on,
  the board server also sends one message to the thread of the task. The server sends the session
  no `status` message.
- A request waits for a task whose result it needs, or that you put before it. When that task is
  dropped, the request waits for you: type `start <task> now` or `/lem drop <task>`. An
  autonomous request does not wait for you: Lem decides from your notes and records the decision.
- GitHub or Lem refuses a merge. A conflict at a merge of the merge agent does not wait for you:
  the task puts its branch on the base again.

To change the acceptance criteria, tell the session of the task what to change, or answer No with
a note where the criteria ask you. Lem then asks for your yes to the changed criteria, each beside
its old text. When your note changes no criterion, Lem follows the instruction or answers your
question. Then it asks for your yes to the same criteria.

## How a task asks you

Each question of a task has one place, and the moment when the task asks decides it. Only a line
or the criteria of a talk move, one time, [when you leave the Mac](#when-you-leave-the-mac).

In a **talk**, a task runs with you and waits for your answer on its request, its order, its
interview or its criteria. A task runs with you, but an [autonomous task](#an-autonomous-task)
and a task of the [night](night.md) run without you. In a talk, the question shows at the Mac,
in one of three forms:

- **A line** in the terminal of the session: a yes or no to the guess of the task, or a value that
  you type. The question of the fast track is a line too.
- **The criteria** for [your yes](#your-yes-to-the-criteria): one review of Plannotator over the
  session of the task, with their explainer page first and the criteria after it.
- **A page** of questions: options, a picture, a chart, or more than one question. The task sends
  it to its thread in [your Inbox](phone.md#answer-from-the-inbox), and shows that thread alone
  over the session. The session shows one line with the link to the thread.

A page over the session does not take the focus, and the sidebar of agterm shows that the session
waits for you. Answer a page of questions in the thread, at the Mac or on your phone, or type your
answer in the session. When you answer one of its questions, the thread stays over the session.
When no question waits, it closes. When you close the thread, its questions wait in the Inbox, and
it opens again only when you tell the session. When you close the criteria with no answer, they
wait in the session.

A page of questions needs the Inbox. When the Inbox does not run, the task sends nothing, and the
session tells you in one line how to start it. When the thread cannot show over the session, the
session tells you why in one line, with the link to the thread and `lem doctor`. The questions
still wait in the thread.

Each other question goes only to the thread of the task in
[your Inbox](phone.md#answer-from-the-inbox), and nothing shows over the session:

- a question after your yes;
- a fact for an investigation, or a choice that the report of an investigation gives you;
- a circuit breaker, the review's stop, a plan to read, a merge that is yours, a blocked task, or
  a task that waits for a release of Lem or for your step;
- in an autonomous task that was open at an [update](update.md#a-live-task-at-an-update), your
  order that names a task that Lem does not have.

The session shows one line: the question, the link to the thread, and "or type your answer
here". When you type your answer in the session, Lem records it and takes the question out
of the Inbox. A second answer to the same question changes nothing.

Lem records an answer in your name only when you give it after Lem asks, in one of three forms:
your reply in the thread of the task, a complete sentence that you type in the session of the
task, or your answer on the page of the criteria. An answer that you typed before the question
does not count, and the session asks you again. The pull request shows your words and their time.
An agent that the session of the task starts cannot act in your name, also with your words.
[Your word on a merge](merge.md#your-word-on-a-merge) gives the rule for a merge.

Your reply goes to the session that sent the question, or to the next session of the task. When the
session of a task that ended closes before your answer, type `/lem new` with the path of the report
of the investigation. When the Inbox does not run, a task cannot ask you a question of the Inbox,
and `lem doctor` tells you what to do.

### A question with options

Each question with options, other than a bare Yes and No, gives what you need to pick in the
message itself, on a page of a talk and in your Inbox:

1. One or two lines of context: what the question decides, and why now.
2. A story of one run in numbered steps, with real names and values.
3. Each option, with its pro and its cost on its own line.
4. The guess of the task, and why.

When the choice changes the steps of a run, a flowchart stands above the question. When you can
see the result, such as a page, the columns of a file or the text of a command, a sketch in the
question shows it, with the words "Sketch, not the product". Lem refuses a page with a question
that does not have one of the four parts, and the session adds that part before you see the
page. A line in the terminal has none of these parts.

For example, "Where does the export put the gift note?" tells in four steps how order 1042 goes
into `orders.csv`. The options "After the notes column" and "Last column" each give a pro and a
cost. A sketch shows the first line of the file for each option, and the guess names step 3 as
its reason.

### When you leave the Mac

While a task waits for you in a talk, the board server reads two facts of the Mac every 10
seconds: the time since the last input of the keyboard or the mouse, and if the screen is locked.
Lem reads nothing else of the keyboard or the screen. When it cannot read the two facts, no question moves.

When the Mac had no input for 10 minutes, or its screen stays locked for 1 minute, the talks
move to your Inbox:

1. The lines and the criteria that wait in the session of each task go to the thread of the
   task, as one message for each task. You answer the criteria there by the
   [same rule](#your-yes-to-the-criteria). A page of questions is in the thread already, and does
   not go again.
2. The page of the criteria over the session closes.
3. The session shows one line: "The questions moved to your Inbox while you were away: LINK. You
   may type your answer here too." The row of the task on the board links to the thread.

The questions of a task do not move while a window of another Mac shows its session. The Mac of
the task cannot tell if you are at that other Mac.

Nothing moves back when you come back. A moved question stays in the Inbox until you answer it
there or in the session, and the talk asks you nothing new while it waits. Lem takes your first
answer. When you type it in the session first, Lem takes the question out of the Inbox. When you
answer again in the other place, Lem tells you which answer it keeps. To change that answer, tell
the session.

When the Inbox does not run or does not take the message, the lines and the criteria stay in the
session.
The server tries again at each pass. The footer of the board shows the error one time, as "The
questions of gift-note could not move to the Inbox", with the reason. The log of the server,
`serve.log` in Lem's home folder, has one line for each move: the task, the number of
questions, the idle time, and if the screen was locked. The limits of 10 minutes and 1 minute are
a first try, and no setting changes them.

### The explainer page

The criteria come with an explainer page. A criterion that your help on a
[breaker](#the-circuit-breaker) changed also comes with one when its question is a page. A breaker
and a pull request come with one too. The explainer page is a short HTML page: the decision first,
one case in steps, charts, and the reasons in closed folds. The page of a pull request has
[its own order](#a-merge-that-is-yours). The task makes it with the plannotator-visual-explainer
skill before it asks you.

A page of questions, the ways of a brainstorm, a
[question after your yes](#a-question-after-your-yes) and a [plan to read](#a-plan-to-read) come
with no explainer page. To get one, write "explain this" on
the page, under "Other" or in the box of the answer. You can also type it in the session or in
your reply in the thread. Lem does not record these words as your answer. Use only short words such
as "explain this" or "what does this mean": a longer sentence is an answer. The session makes the
page, and asks the questions that you did not answer again, with the page.

The explainer page of the criteria starts with what the task builds and why. Each criterion is a
step of that story. In `criteria.md`, a criterion with branches has its flowchart under it, and a
criterion with more than one condition has its case in numbered steps.

When you can see the result of the criteria, their explainer page shows a sketch of it. Such a
result is a page, a layout, or the text that a command shows. A sketch shows data that is not
real: a drawing of the page, or example lines of the text of the command. It has the words "Sketch,
not the product" on it. When the criteria do not set the
layout, the page shows two sketches, "Sketch A" and "Sketch B". To select one, write its letter,
such as "B", in your note. When you select none, Lem selects one, and the pull request gives
its reason. A [question with options](#a-question-with-options) can show a sketch too.

A sketch is never proof that the change works. The proof is the tests of the criteria that have
a test, and the pictures of the real product. When the task cannot make a picture, the pull request tells why, and
that line proves nothing. Some criteria need a check that the evidence cannot do, such as a look at
a page on a phone. The merge agent then names that check and who can do it.

When a question comes with an explainer page, it shows one line under its title: "Explainer:", the
link to the page on the board, and the path of the file. On the criteria at the Mac, the review shows the page itself before the
criteria, and the link opens the board on this computer. In
the Inbox, also for a page of a talk, the link uses the [Tailscale address](phone.md#set-it-up-one-time) of the board, and the message attaches
the page. While the door of the board is closed, the line shows only the path.

At its end, the page has a Markdown copy for agents in a closed fold. Lem keeps each page in the
folder of the task, also after [`state.keep_days`](settings.md#state). The Overview of the task on
the [board](board.md#the-views) lists the pages.

When the skill is not installed, the task does not ask for your yes to the criteria or to a
changed criterion. Its session tells you in one line to run `lem doctor`, which gives the command
that installs the skill. A breaker or a pull request then blocks the task. After the install, type
"go on" in the session of the task.

### Your yes to the criteria

An autonomous task and a task of the night do not ask for your yes. In a talk, the criteria of the
standard track come to you as one review over the session at the Mac, with two documents. First
comes their [explainer page](#the-explainer-page). Then come the criteria, with the line of the
explainer page under their title, and the decision first:

1. The question, with Yes and No, and how Lem reads a note. After your No, your note is there too.
   When the request is not yours, a line tells why, also on the fast track. When the criteria
   come in groups, the question starts with the proposal of the
   [parts](features.md#start-a-feature).
2. One line about the read of the [test readers](#the-words-of-the-pages). Under it, one line of
   the code check: "Code check: Reachable as written", or each obstacle that stops a criterion,
   with its place in the code. When no code check read this text, the line tells why.
3. The full text of `criteria.md`. A changed criterion shows "(changed)" and its text before.
4. "Left out / taken as given": what the task leaves out, and each decision that Lem made without a
   question, each with its reason. When there is nothing, the page has no list.
5. One card for each flagged criterion and for each obstacle that stops a criterion.
6. Closed folds: your directions, what the test readers said, and what the code check found. The
   last fold has each obstacle, also one that stops no criterion.

<img src="assets/screens/criteria-page.png" alt="The criteria page: the question, five criteria, two cards and three closed folds" width="430" height="1757">

*The criteria page at the width of a phone. The picture shows demo data.*

A card gives the case, the doubt, two options with their cost, and Lem's read. To take an option,
answer No and write its code in your note. "3b" is option b of criterion 3, and "O1b" is option b
of obstacle 1. When you answer Yes, the criteria stay as they are, and the lead chooses the way
round each obstacle.

The review has one Approve for the two documents, and a note on the explainer page is a note on
the criteria. Lem reads your answer by one rule:

- Approve, or Yes, with no note: this is your yes.
- No with no note: this is your No. The session asks you what to change.
- A note that names a criterion or the scope: this is your No. When the note asks for a change
  ("3b"), the session changes that criterion. When it asks for none ("why 60?"), the session
  answers. Either way, it asks again.
- A note that takes a way round an obstacle ("O1b"): this is your No. The session keeps it as a
  direction, and asks again.
- A note that only gives a direction, such as "keep the export in UTF-8": the session keeps it
  in `directions.md`. This file never goes into git. Your pick tells if the note is your yes. With
  no pick, the criteria wait for your Yes.
- A page that you close: this is no answer. The criteria wait in the session, or move to your
  Inbox [when you leave the Mac](#when-you-leave-the-mac).

When the file of the explainer page is not there, no review opens. The session makes the page
again, and then opens the review. When it cannot make the page, it tells you in one line which
file is missing, and to run `lem doctor`.

## A question after your yes

A question that a task asks you after your yes to its criteria goes to your Inbox. When it is more
than a yes or no, it gives what you agreed and what the task found, as one case in numbered steps.
Each option tells what you see after it, with its pro and its cost. Then come the guess of the
task with why, and what waits for your answer. Each choice has the parts of a
[question with options](#a-question-with-options) too. Lem refuses a question without these parts.
A chart or a sketch comes when the choice needs one. The task continues with the work that does
not wait for your answer, and repairs a part that your answer makes wrong.

## When you do not answer

While a task runs with you, Lem takes no option for you. A question waits in its one place until
you answer it, and only the work that needs the answer waits with it. A line or the criteria of
a talk change their place only one time, [when you leave the Mac](#when-you-leave-the-mac). An
[autonomous task](#an-autonomous-task) and a [night task](night.md) approve their own criteria
without you.

## An autonomous task

Type `--auto` as the last word of `/lem new`, and the task runs without you from its open up to
its pull request. Only the key at the end does this. The key at a different place opens a task
that runs with you, and so do words such as "go alone on this". Its first line tells you so. A task
of the [night](night.md) runs without you too.

An autonomous task has no talk with you. Lem makes each choice from your project's settings and
notes, such as your [rulings](settings.md#paths). Lem records each decision. The
[ladder](#a-decision-in-doubt) takes each decision in doubt. The personas read the criteria, and
Lem approves them.

These stops still wait for you.

- The [circuit breaker](#the-circuit-breaker) stops it. The breaker is the safety check of each
  task. It stops the task before a step that you cannot undo, or when no option keeps the
  criteria. Its document comes to your Inbox.
- The computer cannot go on, for example when a tool is missing. The task is blocked.
- The task waits for a release of Lem, or for your step
  ([Three points](#three-points)).
- [The review's stop](#the-reviews-stop) asks you what to do after three rounds with a must-fix.
- Your words put the task after a task that Lem does not have, such as "after export-notes
  lands". Then no task opens, and the terminal where you typed `/lem new` asks you: "Which task is
  export-notes? Name the task, or say no order." The board shows the line until your answer
  ([Before the task exists](#before-the-task-exists)).

Lem asks one line for each name that fits no task, and each answer applies only to its name.
Name a task, and the task waits until that task lands. Say "no order", and Lem drops the order of
that name. When no order stays, the task starts at once, and its pull request quotes your order
and tells that you dropped it. A name that fits one task or more asks nothing. The task waits for
each of those tasks that is still open, and its first line names them. An autonomous task that was
open at an [update](update.md#a-live-task-at-an-update) asks this question in its thread in your
Inbox, and builds nothing before your answer. A task of the night asks nothing: when no task fits,
it starts with no order.

The pull request of an autonomous task has the GitHub label `autonomous`. The line
"Autonomous: it ran without the owner from its start; the merge is the owner's." comes first, above
green or not green. Lem approved the criteria without you, so the pull request is not green. No
agent merges it: the merge agent writes its review and calls you. Your Merge at
[the review's stop](#the-reviews-stop) is the one answer that merges it with no merge question:
after a read that says merge, the board server merges it in your name.

No word changes the way a task runs after its open. When you type "go alone" in a task that runs
with you, the task stays with you, and its question still waits. "with me", "busy" and "back" also
move no task. A reply with one of these words in your Inbox is an answer like any other text. To
run an autonomous task with you, type `/lem drop <task>`, then `/lem new` with its request.

An example:

1. You type `/lem new export the notes in date order --auto`. Lem opens export-notes-in-order.
2. Its first line includes "It runs without you to its pull request, and its merge is yours."
3. The task must decide: "Keep an empty cell for a missing note?" Lem takes "Yes" from your
   rulings, and records the decision.
4. The pull request comes with the label `autonomous`, and the merge waits for you.

## A decision in doubt

The build takes each decision in doubt up a ladder, until one level settles it:

1. **The question gate**: a test, a rule or one of your [rulings](settings.md#paths) settles it.
2. **The personas** vote: agents answer as each person that the decision affects.
3. **The dialectic**: two agents argue for and against the option with the most votes.
4. **The experts** answer: one or two agents of [`seats.experts`](settings.md#seats). By default,
   they are Fable on Claude Code and Astra on Codex.

The task takes the pick at once. A pick of the gate or the personas keeps the pull request green.
So does a pick of two experts of two model families who agree. A pick of one expert alone, or of
two experts of one lab who agree, also keeps it green, and the pull request then says that one
lab settled it. Set `branch.one_lab = "owner"` in
[the settings](settings.md#branch) to merge such a pull request yourself. A pick of the dialectic
or of the lead makes the pull request not green.

## The circuit breaker

The breaker stops one task, and the other tasks go on. It has two causes:

- the next step cannot be undone: it deletes data, writes to another system, sends a message to a
  person, or spends money;
- no option of the ladder keeps a criterion that you approved.

A task that takes longer than expected does not stop. The task writes a document: the case that
broke, its root cause, the options, a recommendation and the assumptions. The board shows it first,
and the board server sends it to the thread of the task in
[your Inbox](phone.md#answer-from-the-inbox). The message starts with the line of its
[explainer page](#the-explainer-page), and attaches the page. Then come two or three lines of the
document about what stopped and why. Then the question gives each option of the document by its
letter, and Drop, with the option that the document recommends and why. Then come the options and
the recommendation, and the chart of the case. The other parts of the document are in closed
folds. A document with no options asks "Help or Drop?".

<img src="assets/screens/breaker-message.png" alt="A breaker in the Inbox: Help, Park or Drop first, the options, and closed folds" width="430" height="1399">

*A breaker in the Inbox at the width of a phone. The picture shows demo data.*

Answer in its thread in the Inbox, or type your answer in the session of the task:

- **An option**, such as "A": your decision. The session records it and builds it.
- **Help**, or your own words in the Inbox: you talk it through with the session of the task. The
  task goes on from what you decide.
- **Drop**, or `/lem drop <task>`: the task ends, and nothing is merged. The worktree goes, and the
  files and the commits of the branch stay.

`/lem resume <task>` opens the talk again after a drop. It also brings back a task that you
parked with an older release of Lem. After
[`state.keep_days`](settings.md#state), Lem cannot resume a dropped task: type `/lem` and its
request to start a new task.

When your help changes a criterion, Lem asks you one question where you gave your help. For
example: "Before: The row shows the owner. After: The row shows the owner's name. Yes or No?"
Only a bare Yes or No answers it. When the criterion has a chart, or its text before or after
holds a table, a picture or a chart, the question is a page: the chart or the texts show under it,
and it comes with an [explainer page](#the-explainer-page). With No, the criterion gets its text before again, and Lem asks
you what it must say. An autonomous task asks this question too, because the change is yours. Until
you answer, only the work that needs that criterion waits.

## The review's stop

An agent reviews each change before its pull request. When three review rounds in a row each find a
must-fix, the task stops at the third round. A new start of the landing does not reset this count.
Only a round with no must-fix ends it. No builder and no review round starts before your answer.
This rule also applies to an autonomous task.

The board server sends the question to the thread of the task in
[your Inbox](phone.md#answer-from-the-inbox), and the board shows the task in **Waits for you**. The
message starts with "Repair, Merge or Drop?". Then it tells why the task stopped, and gives the
must-fix count of each round: "3 rounds in a row: 11, 9, 2". Then it gives each open must-fix with
its place in the code. Then it gives each other reason why the pull request is not green, such as
"decision 3, taken by the dialectic: keep the notes in the order of their dates". Last, it names the
commit that the round reviewed, and attaches the diff of that commit against the base. The line of
the stop in the session of the task also gives each of these other reasons and the path of this
diff. When your Inbox refuses the file, the message says that it is missing. Lem recommends no option.

Answer in its thread in the Inbox, or type your answer in the session of the task:

- **Repair**: a builder fixes the open must-fix, and one more review round starts. When that round
  finds a must-fix, the task stops again and asks you again.
- **Merge**: Lem writes each open must-fix as an item in `docs/backlog/` and pushes the items to
  the branch. The pull request is not green and names each item. Your answer approves its merge in
  your name with the reasons that the question gave, also for an autonomous task, while the change
  stays the one that you answered. Then the merge agent reads the change. When its verdict is
  merge, the board server merges the pull request in your name, and no second question comes. The
  merge question comes to your Inbox only for a reason that the question did not give: a new
  reason after your answer, or a call of the merge agent. "I review this one" after your answer
  also makes the merge yours again. When Lem cannot write or push an item, nothing merges, and a
  new message tells you why.
- **Drop**: the task ends, as with `/lem drop <task>`. Its pull request stays open for you to
  close.

## A plan to read

After `/lem <request>, plan only`, or after "Stop after the plan" in the interview, the plan comes
to the thread of the task in your Inbox as one message. It starts with the first paragraph of a
short summary by the lead, which tells what the plan builds. Then come **Build** and **Drop**, and
the rest of the summary. It gives the number of tasks, if the plan gets the full review, and a
chart where the plan branches. The message attaches the plan. Answer in the thread, or type "build
it" in the session of the task.

A plan to read comes with no explainer page. When you ask for one in the thread, the session
answers there and attaches the page. When you ask in the session, it gives you the path of the
page. The board shows the page on the Overview of the task.

<img src="assets/screens/plan-message.png" alt="A plan in the Inbox: Build and Drop first, the summary with its chart, and closed folds" width="430" height="1315">

*A plan in the Inbox at the width of a phone. The picture shows demo data.*

## A merge that is yours

After the [merge review](merge.md#the-merge-review), the merge question comes to your Inbox at
once. It attaches the
merge agent's review and the explainer page of the pull request, and shows the pictures of the
task. Under the question are the options that Lem took for you. Then come the approved criteria
and the other decisions that were taken for you, each in a closed fold. When Lem asks you again
about a new commit of the same task, the first line names the day and the short commit of your last
look. For example: "The explainer page opens with what changed since your last look, on 8 December
(a1b2c3d)". This line is not there when the commit of your last look is not in the repository, or
when the question comes without its page. When your earlier Merge did not go through, the next line
tells you this, and why.

The explainer page of a merge shows no code, and it has more text than pictures. Its parts come
in this order:

1. The verdict: "Green.", or "Not green:" and each reason on a line of its own.
2. The checks in one line, such as "Checks: 6 commands passed".
3. Each acceptance criterion and what proves it.
4. Each decision: the decisions that were taken for you, the decisions that you took, and the
   decisions in the notes of the build.
5. Today and After: the story of your request, as the change built it.
6. What is still open: first what keeps the pull request from green, then the notes. A finding
   tells what a person sees, not the code.
7. The files, in a closed fold.

A flowchart comes only when the change alters the steps of a run. A picture of the product comes
only when a person sees the change. Lem keeps no page that does not have the verdict, each reason,
the checks line and each decision that was taken for you. The merge agent reads the code for you.

When Lem asks you to merge the change yourself, the explainer page can end with a closed section,
"Check your read". It has one to three questions about the change. Each question is about a thing
that the title does not tell: another place that the change has an effect on, a case that it does
not do, or an unusual input. Each answer is in a closed fold of its own, and tells in plain words
what the change does for a person. The merge agent writes the questions with its review. You do not
have to open the section. Lem records nothing that you do in it, and the merge does not wait for
it. When the merge agent merges the change itself, or has no question to ask, the page has no such
section.

When Lem asks you again about a new commit, the page starts with "What changed since your last
look". Each reason for a change has one short section with its commit. A reason is a finding of the
review, a gap that the merge agent found, or a repair of a failed check or a conflict. Then the page
tells what the base brought in, and gives a link to the whole diff. Your last look is the last merge
question that went to you with its page. Its commit can go from the repository, for example after a
force push. Then the page starts with one line that tells this, and shows the full change.

After a builder repaired a conflict with the base, the page usually has the part "The repair". It
comes before the verdict, and after "What changed since your last look" when the page has that
part. The builder copies each part that the repair did not touch from the page of the commit
before.
[The pull request](pull-request.md#what-it-says) tells which parts the builder made again.

To read the diff and put notes on its lines, type
`plannotator review PR_URL` in a terminal, with the address of the pull request. A merge that the
merge agent makes sends you no message. The weekly digest tells you about it.

## What Lem tells you

Lem sends three messages to your Inbox outside a task. The weekly digest and the proposals of
the scan ask you nothing. The review asks you Keep or Drop:

- **The weekly digest.** On Monday at 08:00 local time, or when it next starts, the board server
  of each computer sends one message for each repository. It lists each task that merged on that
  computer since the last digest: the pull request, who merged it and how, and why. Its last line
  is about the tasks that waited on a question of yours after your yes to their criteria:

    > 3 tasks waited on a question of yours after your yes: 12 min, 50 min, 6 h; the longest in
    > gift-note-in-export; 2 past 30 minutes.

    A week with no merge and no such wait sends nothing.

- **The review.** After its reviewer agent, each [retro](night.md#the-retro) sends one message
    or none to the [review](night.md#the-review) of the repository, in its one thread. The review
    asks Keep or Drop on the open findings of the night and the retro with the highest harm, 5 or
    fewer. It attaches a page that explains them. Your Keep writes an item on the Backlog of the
    board, and your Drop writes your no. A new review replaces the old review. When no
    finding is open, Lem withdraws the questions of the review. A message also attaches the
    record of each run for agents. It gives one line of each retro run: the decisions that the
    agents of the build took and the plan did not, for each task of the standard track:

    > builder decisions the plan did not take: 23 in 9 tasks (gift-note-in-export 3, ...)

    When the findings to ask do not change, this line goes alone, with no question.

- **The proposals of the scan.** Each run of [the scan](scan.md) that filed proposals sends one
    message when all its proposals have a verdict. Its file lists each repository with its
    proposals, their verdicts and the item of each refuted proposal. A note on this file does
    not go to the item.

## What waits for you

Type `/lem` for one list, at once. Each thing that waits for you is one line: the task, what
waits, and where you answer it. That place is the session of the task, its thread in your Inbox,
or the address of the pull request. A [line of `/lem new`](#before-the-task-exists) that
waits before its task exists is one line too, with the session that asks it. For example:

```text
plan-limit-chip-fits-the-card: here or new? In session shop-notes at the Mac.
gift-note-in-export: Approve the criteria. In the session of gift-note-in-export.
export-dates: Merge the pull request #44. At https://github.com/OWNER/REPO/pull/44.
```

With nothing that waits, the line is "Nothing waits for you." When Lem cannot see the sessions or
GitHub, a last line says so. A question that a task asks after your yes is not on the list: the
Inbox shows it.

The lines of `/lem new` come first. Then the most urgent thing comes first: breakers and stopped
sessions, then questions and other waits, then plans to read, then merges. In a group, the oldest
wait comes first.

A task is on the list only while it waits for you: not while its session works on your answer.
A careful change that the merge agent merged is in **Done**, and its Overview shows the review of
the merge agent. What the [night and the retro](night.md) propose waits in
[the review](night.md#the-review) in your Inbox, and [a message](#what-lem-tells-you) tells you
what [the scan](scan.md) proposes.

The board shows the same list in its view **Waits for you**. Click a stack to show a row for each
thing. Click a row to go to the session of its task, or to the session that asks a line of
`/lem new`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/task-dark.png">
  <img src="assets/screens/task-light.png" alt="A task on the board, with the merge review first on its Overview" width="1440" height="900">
</picture>

*A task on the board, on its Overview. The picture shows demo data.*

### Before the task exists

`/lem new` can ask you a line before its task exists. The line waits in the session where you
typed the request. These are the three lines:

- Where the shape runs: "Shape plan-limit-chip-fits-the-card here or in a new session?
  (here/new)"
- The task that the order of an [autonomous task](#an-autonomous-task) names, when Lem does not
  have it: "Which task is export-notes? Name the task, or say no order."
- Your ask in your words, when you give a ticket and your project has no tracker: "This project
  has no tracker, so Lem cannot read MBZ-12: what is the ask, in your words?"

While the line waits, it has a row in **Waits for you** on the board, before the rows of the
tasks, and `/lem` lists it first. The row names the session that asks, as "Waits in session
shop-notes at the Mac". At the Mac, click the row to go to that session. On your phone, the row
has no link ([Where you answer](board.md#where-you-answer)).

Your answer takes the row off. When your words are not an answer, the session asks the line
again, and the row stays. When you drop the request, the row goes. When the session closes before
your answer, the row goes, and nothing asks you again: type the request again where you want it.
A session outside agterm puts no line on the board.

## The words of the pages

- **Test reader (persona)**: an agent that reads the criteria as one person of your project.
- **Code check**: agents read the criteria against the code before your yes, to find obstacles.
- **Lem's read**: the option that the session thinks is best. Lem acts on it only on your answer.
- **Breaker**: the circuit breaker. It stops one task and asks you how to continue.
- **Help**, **Drop**: your answers to [a breaker](#the-circuit-breaker), with each
  option of its document.
- **Repair**, **Merge**, **Drop**: your three answers to [the review's stop](#the-reviews-stop).
- **Build**: builders, the tester and the writer start.
- **Autonomous task**: a task that you open with `--auto` at the end of `/lem new`, or a night
  task. It runs without you up to its pull request, and the merge is yours.
