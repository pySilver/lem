# When Lem needs you

## Three points

A task usually needs you at three points:

1. **The shape**, on the standard track: an interview if needed, and your yes to the acceptance
   criteria when [the task needs it](flow.md#the-standard-track).
2. **A stop**: a [circuit breaker](#the-circuit-breaker) stops a task and leaves a document for
   you, or [the review's stop](#the-reviews-stop) asks you how to continue.
3. **A pull request that the merge agent calls you for**: you read its review, and merge.

[How a task asks you](#how-a-task-asks-you) gives the place of each question, and the
[board](board.md#where-you-answer) shows it. The build asks you nothing. When you go away,
[five words](#when-you-go-away) let tasks go on without you. A task can also need you at other
times:

- On the fast track, the one criterion of a ticket that another person wrote waits for your yes.
- A plan waits for your read when you asked for the plan only: `/lem <request>, plan only`.
  [A plan to read](#a-plan-to-read) tells how you answer.
- When the session of a task does no work for 45 minutes, the board server sends it the message
  `lem: <task> status`. When the session still does no work 10 minutes later, the server opens
  one fresh session beside it. The fresh session reads the state of the task and continues the
  work. The server does this only when it can read the work of the session. When it cannot, it
  opens no session, and the task waits for you as "no work seen". Look at the session in agterm
  first, because it can still work. When the fresh session also does no work for 55 minutes, the
  task waits for you as "session stopped". The server opens no second fresh session. A click on
  the row on the board opens a fresh session.
- A step of an open pull request, or of the cleanup after a merge, can be due with no work on
  it in the session. After 45 minutes, the task waits for you with the name of the
  step, when it has no other row. With the Inbox on, the row goes there as a note. Go to the
  session from the row, and tell it to go on.
- A task is blocked when a tool or the computer fails, or when it comes from an
  [older release](update.md#a-task-of-an-older-release).
- A request waits for a task whose result it needs, or that you put before it. When that task is
  dropped, the request waits for you: type `start <task> now` or `/lem drop <task>`.
- GitHub or Lem refuses a merge. A conflict at a merge of the merge agent does not wait for you:
  the task puts its branch on the base again.

To change the acceptance criteria, tell the session of the task what to change, or answer No with
a note where the criteria ask you. Lem then asks for your yes to the changed criteria, each beside
its old text. When your note changes no criterion, Lem follows the instruction or answers your
question. Then it asks for your yes to the same criteria.

## How a task asks you

Each question of a task has one place, and the moment when the task asks decides it.

In a **talk**, a task runs with you and waits for your answer on its request, its order, its
interview or its criteria. A task runs with you until you say "go alone" or "busy"
([below](#when-you-go-away)), and a task of the [night](night.md) runs without you. In a talk, the
question shows only at the Mac, in one of two forms:

- **A line** in the terminal of the session: a yes or no to the guess of the task, or a value that
  you type. The one criterion of the fast track is a line too.
- **A page** of Plannotator over the session of the task: options, a picture, a chart, the
  acceptance criteria, or more than one question. The page does not take the focus, and the
  sidebar of agterm shows that the session waits for you.

Nothing of a talk goes to your Inbox. When you go away from the Mac, or close a page with no
answer, the question waits in the session. When you say "go alone" or "busy" while a page is open,
the page closes, and Lem takes the recommended option of each question. The criteria have no
recommended option: after the read of the personas, Lem approves them as they are written, and
records this decision. Under "busy", the criteria of a request that another person wrote still wait
for your yes.

Each other question goes only to the thread of the task in
[your Inbox](phone.md#answer-from-the-inbox):

- a question after your yes;
- a fact for an investigation, or a choice that the report of an investigation gives you;
- a circuit breaker, the review's stop, a plan to read, a merge that is yours, or a blocked task.

The session shows one line: the question, the link to the thread, and "or type your answer
here". When you type your answer in the session, Lem records it and takes the question out
of the Inbox. A second answer to the same question changes nothing.

Your reply goes to the session that sent the question, or to the next session of the task. When the
session of a task that ended closes before your answer, type `/lem new` with the path of the report
of the investigation. When the Inbox does not run, a task cannot ask you a question of the Inbox,
and `lem doctor` tells you what to do.

### The explainer page

Each page, and each question in your Inbox that is more than a line, comes with an explainer page.
A breaker, a plan to read and a pull request also come with one. The explainer page is a short HTML
page: the decision first, one case in steps, charts, and the reasons in closed folds. The task makes
it with the plannotator-visual-explainer skill before it asks you.

When you can see the result of the criteria, their explainer page shows a sketch of it. Such a
result is a page, a layout, or the text that a command shows. A sketch shows data that is not
real: a drawing of the page, or example lines of the text of the command. It has the words "Sketch,
not the product" on it. When the criteria do not set the
layout, the page shows two sketches, "Sketch A" and "Sketch B". To select one, write its letter,
such as "B", in your note. When you select none, Lem selects one, and the pull request gives
its reason.

A sketch is never proof that the change works. The proof is the tests of the criteria and the
pictures of the real product. When the task cannot make a picture, the pull request tells why, and
that line proves nothing. Some criteria need a check that the evidence cannot do, such as a look at
a page on a phone. The merge agent then names that check and who can do it.

Under its title, the question shows one line: "Explainer:", the link to the page on the board, and
the path of the file. At the Mac, the link opens the board on this computer. In the Inbox, the link
uses the [Tailscale address](phone.md#set-it-up-one-time) of the board, and the message attaches
the page. While the door of the board is closed, the line shows only the path.

At its end, the page has a Markdown copy for agents in a closed fold. Lem keeps each page in the
folder of the task, also after [`state.keep_days`](settings.md#state). The Overview of the task on
the [board](board.md#the-views) lists the pages.

When the skill is not installed, the task does not ask you. Its session tells you in one line to
run `lem doctor`, which gives the command that installs the skill. A breaker, a plan to read or a
pull request then blocks the task. After the install, type "go on" in the session of the task.

### Your yes to the criteria

In a talk, the criteria of the standard track come to you as one page over the session at the Mac.
When you are busy, the criteria of a request that another person wrote go to the Inbox instead, as
one message with the same text. After the line of the [explainer page](#the-explainer-page), the
decision is first:

1. The question, with Yes and No, and how Lem reads a note. After your No, your note is there too.
   When the request is not yours, a line tells why, also on the fast track.
2. One line about the read of the [test readers](#the-words-of-the-pages).
3. The full text of `criteria.md`. A changed criterion shows "(changed)" and its text before.
4. One card for each flagged criterion and for each obstacle of the code check.
5. Closed folds: your directions, what the test readers said, and what the code check found.

<img src="assets/screens/criteria-page.png" alt="The criteria page: the question, five criteria, two cards and three closed folds" width="430" height="1757">

*The criteria page at the width of a phone. The picture shows demo data.*

A card gives the case, the doubt, two options with their cost, and Lem's read. To take an option,
answer No and write its code in your note. "3b" is option b of criterion 3, and "O1b" is option b
of obstacle 1. When you answer Yes, the criteria stay as they are, and the lead chooses the way
round each obstacle.

Lem reads your answer by one rule:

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
- A page that you close: this is no answer. The criteria wait in the session.

To put a note on one line of the criteria in the Inbox, use the copy of `criteria.md` that the
question attaches.

## A question after your yes

A question that a task asks you after your yes to its criteria goes to your Inbox. When it is more
than a yes or no, it gives what you agreed and what the task found, as one case in numbered steps.
Then come a chart, each option with what you see after it, the guess of the task, and what waits for
your answer. Lem refuses a question without these parts. The task continues with the work that does
not wait for your answer, and repairs a part that your answer makes wrong.

## When you do not answer

While a task runs with you, Lem takes no option for you. A question waits in its one place until
you answer it, and only the work that needs the answer waits with it. A [night task](night.md)
approves its own criteria without you.

## When you go away

Five words let tasks go on without you, and bring them back to you:

- **"go alone"**: one task goes on without you from now, at any stage. Each question of the task
  that waits for you ends: its page closes, or it goes out of your Inbox. A note on the criteria
  that you wrote before the word is read first. The task takes the recommended option of each
  question, or its guess, and Lem records it as a decision of Lem's. The personas read the criteria,
  the ladder settles each criterion that they flag, and Lem approves the criteria. No criteria page
  comes to you. The task goes on to a pull request. The merge is yours, also when the pull request
  is green. The pull request says "It ran without the owner from" and the time. The decisions of the
  pull request list each option that Lem took for you.
- **"go alone, plan only"**: the same, but the task stops after its plan, with one message in the
  thread of the task. The message starts with the line of the explainer page of the plan. Then
  comes the first paragraph of the summary of the plan, then "Build" and "Drop", then the rest of
  the summary. Then it gives each option that Lem took
  for you. The criteria and the other decisions are in
  closed folds, and the message attaches the plan. Answer "Build" or "Drop". A later "go alone"
  removes this stop, but not the stop of a task that you opened with "plan only". On the fast track,
  or after the plan is committed, this word works as "go alone" if the task has no stop.
- **"with me"**: the task asks you again. The options that Lem took stay, and the merge stays yours.
- **"busy"**: each task on this computer goes alone, in each repository of the board, and on each
  computer [joined to the board](two-computers.md#two-computers-one-address). A task that you open
  while you are busy starts alone. A ticket or an item that another person wrote waits for your yes
  to its criteria until you say "go alone" on that task. If your Inbox does not run, the task keeps
  its row in "Waits for you", and the board server tries again.
- **"back"**: each task that went alone only because you were busy asks you again. A task with its
  own "go alone" stays alone until your "with me" on it.

Type the word in the session of the task. Or reply with only the word in the thread of the task
in your Inbox. In any session, type `/lem go-alone <task>`, `/lem with-me <task>`, `/lem busy` or
`/lem back`. A reply of "busy" or "back" in the thread of any task acts on all tasks.

A circuit breaker, the review's stop, a plan to read and a merge that is yours still come to your
Inbox. When the
criteria were approved without you, the pull request is not green. After a merge of the task
started, "go alone" changes nothing. A task that ended can leave a choice in your Inbox.
"go alone" and "busy" take no option of it, and the choice waits for your pick.

An example:

1. At 08:00 you type `/lem busy`. export-notes-in-order is in its interview.
2. Its question "Keep an empty cell for a missing note?" waits in its session. Lem takes "Yes",
   the recommended option, and records it as a decision of Lem's.
3. At 12:00 you type `/lem back`. The next question of export-notes-in-order comes to you.

## A decision in doubt

The build takes each decision in doubt up a ladder, until one level settles it:

1. **The question gate**: a test, a rule or one of your [rulings](settings.md#paths) settles it.
2. **The personas** vote: agents answer as each person that the decision affects.
3. **The dialectic**: two agents argue for and against the option with the most votes.
4. **Two experts** answer: the latest Anthropic Fable, and the latest OpenAI Astra through Codex.

The task takes the pick at once. A pick of the gate or the personas keeps the pull request green.
So does a pick of two experts who agree, or of the one expert without Codex. The pull request
then says that one lab settled it. Set `branch.one_lab = "owner"` in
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
- **Park**, `/lem park <task>`: the task stops, and nothing is merged. The worktree, the branch
  and the files stay.
- **Drop**, or `/lem drop <task>`: the task ends, and nothing is merged. The worktree goes, and the
  files and the commits of the branch stay.

`/lem resume <task>` opens the talk again after a park or a drop. After
[`state.keep_days`](settings.md#state), Lem cannot resume a dropped task: type `/lem` and its
request to start a new task.

When your help changes a criterion, Lem asks you one question where you gave your help. For
example: "Before: The row shows the owner. After: The row shows the owner's name. Yes or No?"
Only a bare Yes or No answers it. With No, the criterion gets its text before again, and Lem asks
you what it must say. "go alone" and "busy" do not close these questions. Until you answer, only
the work that needs that criterion waits.

## The review's stop

An agent reviews each change before its pull request. When three review rounds in a row each find a
must-fix, the task stops at the third round. A new start of the landing does not reset this count.
Only a round with no must-fix ends it. No builder and no review round starts before your answer,
also in a task that goes alone.

The board server sends the question to the thread of the task in
[your Inbox](phone.md#answer-from-the-inbox), and the board shows the task in **Waits for you**. The
message starts with "Repair, Merge or Drop?". Then it tells why the task stopped, and gives the
must-fix count of each round: "3 rounds in a row: 11, 9, 2". Last, it gives each open must-fix with
its place in the code. Lem recommends no option.

Answer in its thread in the Inbox, or type your answer in the session of the task:

- **Repair**: a builder fixes the open must-fix, and one more review round starts. When that round
  finds a must-fix, the task stops again and asks you again.
- **Merge**: Lem writes each open must-fix as an item in `docs/backlog/` and pushes the items to
  the branch. The pull request is not green and names each item. Your answer approves its merge
  while the change stays the one that you answered. When Lem cannot write or push an item, nothing
  merges, and a new message tells you why.
- **Drop**: the task ends, as with `/lem drop <task>`. Its pull request stays open for you to
  close.

## A plan to read

After `/lem <request>, plan only`, or ["go alone, plan only"](#when-you-go-away), the plan comes
to the thread of the task in your Inbox as one message. It starts with the line of its
[explainer page](#the-explainer-page). Then the first paragraph of a short summary by the lead
tells what the plan builds. Then come **Build** and **Drop**, and the rest of the summary. It
gives the number of tasks, if the plan gets the full review, and a chart where the plan branches.
The message attaches the plan and the explainer page. Answer in the thread, or type "build it" in
the session of the task.

<img src="assets/screens/plan-message.png" alt="A plan in the Inbox: Build and Drop first, the summary with its chart, and closed folds" width="430" height="1315">

*The plan of a task that went alone, in the Inbox at the width of a phone. The picture shows demo
data.*

## A merge that is yours

After the [merge review](merge.md#the-merge-review), the merge question comes to your Inbox at
once. It attaches the
merge agent's review and the explainer page of the pull request, and shows the pictures of the
task. To read the diff and put notes on its lines, type
`plannotator review PR_URL` in a terminal, with the address of the pull request. A merge that the
merge agent makes sends you no message. The weekly digest tells you about it.

## What Lem tells you

Three messages in your Inbox ask you nothing:

- **The weekly digest.** On Monday at 08:00 local time, or when it next starts, the board server
  of each computer sends one message for each repository. It lists each task that merged on that
  computer since the last digest: the pull request, who merged it and how, and why. Its last line
  is about the tasks that waited on a question of yours after your yes to their criteria:

    > 3 tasks waited on a question of yours after your yes: 12 min, 50 min, 6 h; the longest in
    > gift-note-in-export; 2 past 30 minutes.

    A week with no merge and no such wait sends nothing.

- **The proposals.** After its reviewer agent, each [retro](night.md#the-retro) sends one
    message for each night and retro whose proposals all have a verdict. The message attaches a
    file: each proposal, the verdict of the reviewer agent, and the Backlog item that the proposal
    became. A note on a line of the file goes to the item of that proposal on the board, and the
    next retro reads it. A note starts no task and drops no item.

- **The proposals of the scan.** Each run of [the scan](scan.md) that filed proposals sends one
    message when all its proposals have a verdict. Its file lists each repository with its
    proposals, their verdicts and their items. A note on this file does not go to the item.

## What waits for you

Type `/lem` for the board and one list. Each task that waits for you is one entry, with its
things under it. A question that a task asks after your yes is not on the list: the Inbox shows
it.

The most urgent thing comes first: breakers and stopped sessions, then questions and other waits,
then plans to read, then merges. In a group, the oldest wait comes first.

A task is on the list only while it waits for you: not while its session works on your answer.
A careful change that the merge agent merged is in **Done**, and its Overview shows the review of
the merge agent. What the [night and the retro](night.md) and [the scan](scan.md) propose waits
in the board's [**Backlog**](board.md#the-reviewers-items), and [a message](#what-lem-tells-you)
tells you about it.

The board shows the same list in its view **Waits for you**. Click a stack to show a row for each
thing. Click a row to go to the session of its task.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/task-dark.png">
  <img src="assets/screens/task-light.png" alt="A task on the board, with the merge review first on its Overview" width="1440" height="900">
</picture>

*A task on the board, on its Overview. The picture shows demo data.*

## The words of the pages

- **Test reader (persona)**: an agent that reads the criteria as one person of your project.
- **Code check**: agents read the criteria against the code before your yes, to find obstacles.
- **Lem's read**: the option that the session thinks is best. Lem acts on it only on your answer.
- **Breaker**: the circuit breaker. It stops one task and asks you how to continue.
- **Help**, **Park**, **Drop**: your answers to [a breaker](#the-circuit-breaker), with each
  option of its document.
- **Repair**, **Merge**, **Drop**: your three answers to [the review's stop](#the-reviews-stop).
- **Build**: builders, the tester and the writer start.
- **go alone**: your word that lets one task go on without you, up to a pull request.
- **busy**: your word that lets each task go on without you, until you say "back".
