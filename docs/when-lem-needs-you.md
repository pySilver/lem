# When Lem needs you

## Three points

A task usually needs you at three points:

1. **The shape**, on the standard track: an interview if needed, and your yes to the acceptance
   criteria when [the task needs it](flow.md#the-standard-track).
2. **A circuit breaker**: a task stops, and leaves a document for you.
3. **A pull request that the merge agent calls you for**: you read its review, and merge.

You answer the shape in the session of the task. You answer a circuit breaker in the thread of
the task in [your Inbox](phone.md#answer-from-the-inbox), or you type the answer in the session.
[How a task asks you](#how-a-task-asks-you) gives the place of each question, and the
[board](board.md#where-you-answer) shows it.
The build asks you nothing. When you go away, [five words](#when-you-go-away) let tasks go on
without you. A task can also need you at other times:

- On the fast track, the one criterion of a ticket that another person wrote waits for your yes.
- A plan waits for your read when you asked for the plan only: `/lem <request>, plan only`.
  [A plan to read](#a-plan-to-read) tells how you answer.
- When the session of a task does no work for 55 minutes, the board server opens a fresh session
  one time. When that session also stops, the task waits for you as "stopped". When the server
  cannot read the work of the session, the task waits for you as "no work seen". Look at the
  session in agterm first, because it can still work. A click on its row on the board starts a
  fresh agent, and goes to it.
- A step of an open pull request, or of the cleanup after a merge, can be due. The session of
  the task can show no work on it. After 45 minutes, the task waits for you with the name of the step.
  This needs a live session whose work Lem can read. The task gets this row only when it has no
  other row.
  Lem sends the session no wake for it. With the Inbox on, the row goes there as a note. Go to the
  session from the row, and tell it to go on. The row goes when the step moves or the session
  works again.
- A task is blocked when a tool or the computer fails, or when it comes from an
  [older release](update.md#a-task-of-an-older-release).
- A request waits for a task whose result it needs, or that you put before it. When that task is
  dropped, the request waits for you: type `start <task> now` or `/lem drop <task>`.
- GitHub or Lem refuses a merge. When GitHub refuses a merge of the merge agent because of a
  conflict, the task does not wait for you. It puts its branch on the base again.

To change the acceptance criteria, tell the session of the task what to change, or answer No with
a note where the criteria ask you. The session shows each changed criterion beside its old text, and Lem asks
for your yes to the changed criteria. The pull request says that they changed after the personas'
read. When your note changes no criterion, Lem follows the instruction or answers your question. Then
it asks for your yes to the same criteria.

## How a task asks you

A task writes each question one time, and the question has one place. The moment when the task
asks decides the place.

A task is in a **talk** with you when it runs with you and waits for your answer. It waits on its
request, its order, its interview or its criteria. A task runs with you until you say "go alone" or "busy"
([below](#when-you-go-away)), and a task of the [night](night.md) runs without you. In a talk, the
question shows only at the Mac, in one of two forms:

- **A line** in the terminal of the session. A line is a yes or no to the guess of the task, or a
  value that you type. The one criterion of the fast track is a line too.
- **A page** of Plannotator over the session of the task. A page is for options, a picture, a
  chart, the acceptance criteria, or more than one question. The page does not take the focus.
  While the page is open, the sidebar of agterm shows that the session waits for you.

Nothing of a talk goes to your Inbox. When you go away from the Mac, the question waits in the
session. When you close a page with no answer, the session continues in the terminal, and the
question waits. The session opens the page again only when you tell it to. When you say "go
alone" or "busy" while a page is open, the page closes, and Lem takes the recommended option of
each question. The page of the acceptance criteria has no recommended option. After the read of
the personas, Lem approves the criteria as they are written, and records this decision. Under
"busy", the page of criteria that another person wrote stays open and waits for your yes.

Each other question goes only to the thread of the task in
[your Inbox](phone.md#answer-from-the-inbox):

- a question after your yes;
- a fact for an investigation;
- a choice that the report of an investigation gives you, when the task found no bug or answered
  a question;
- a circuit breaker, a plan to read, a merge that is yours, or a blocked task.

No page opens. The session shows one line: the question, the link to the thread, and "or type your
answer here". There is one exception: you can type your answer in the session. Lem then records
it and takes the question out of the Inbox. A second answer to the same question changes nothing.

The session of the task sends its own question to the Inbox, so your reply comes back to that
session. When no session runs the task, the board server sends the question, and your reply goes
to the next session of the task. A task that ended gets no next session. When its session closes
before your answer, no session reads your pick: type `/lem new` with the path of the report of the
investigation. When the Inbox does not run, a task cannot ask you a question of
the Inbox, and `lem doctor` tells you what to do.

### Your yes to the criteria

In a talk, the criteria of the standard track come to you as one page over the session at the Mac.
Nothing goes to the Inbox. When you are busy, the criteria of a request that another person wrote go to the Inbox
instead, as one message with the same text. The decision is first. The page has these parts, in
this order:

1. The question, with Yes and No. Under it, one line tells how Lem reads a note. When the session
   asks again after your No, your note is in the question too.
2. One line about the [test readers](#the-words-of-the-pages): how many read the criteria, and
   how many criteria they flagged. When the two AI models do not agree, the line says so. When the test readers did not read the criteria, the line tells why.
3. The full text of `criteria.md`.
4. The cards, under "The flags and obstacles". Each criterion that a test reader flagged has one
   card. Each obstacle that the [code check](flow.md#the-standard-track) found has one card too.
5. Closed folds: your directions, what the test readers said, and what the code check found.

<img src="assets/screens/criteria-page.png" alt="The criteria page of board-row-shows-owner: the question with Yes and No, the line about the read, five criteria, the card of criterion 3, the card of obstacle 1, and three closed folds" width="430" height="1757">

*The criteria page at the width of a phone. Look at the order: the question first, then the
criteria, then the cards, then the closed folds. The picture shows demo data.*

A card has these parts:

- the case, and the doubt in one line;
- two options, each with its cost in plain words;
- "Lem's read", the option that the session of the task thinks is best;
- how to take an option: answer No, and write the code of the option in your note.

The code of an option is the number of the criterion and a letter, for example "3b". The code of
a way round an obstacle starts with "O", for example "O1b". The page has no recommended option.
Lem does not act on "Lem's read" without your answer. When you answer Yes, the criteria stay as
they are, and the lead chooses the way round each obstacle.

Before you see the page, the session can take a better sentence that a test reader gave for a
criterion. The rule of the criterion must stay the same. That criterion shows "(changed)", and
the line "Original:" with its first text under it.

After your change, a changed criterion shows "(changed)" and its text before. A removed
criterion shows "(removed)", and an added criterion shows "(added)".

Lem reads your answer by one rule:

- Approve, or Yes, with no note: this is your yes.
- No with no note: this is your No. The session asks you what to change.
- A note that names a criterion or the scope: this is your No. When the note asks for a change,
  for example "3b", the session changes that criterion. When it asks for none, for example "why
  60?", the session answers and changes nothing. Either way, it asks again.
- A note that takes a way round an obstacle, for example "O1b": this is your No. The session
  keeps your choice as a direction, changes no criterion, and asks again.
- A note that only gives a direction: the session keeps it as a direction in `directions.md`.
  This file is in the folder of the task, which never goes into git. Your pick tells if the note
  is your yes.
- A page that you close: this is no answer. The criteria wait in the session.

An example of a note that only gives a direction:

1. You press Approve and write "keep the export in UTF-8". This is your yes. The note goes into
   `directions.md`.
2. You pick No and write the same note. This is your No. The session keeps the note as a
   direction, changes no criterion, and asks for your yes again on the same text.
3. You write the same note and pick nothing. The session keeps the note as a direction, and the
   criteria wait for your Yes.

The session tells you in one line how it read each note. To put a note on one line of the
criteria in the Inbox, use the copy of `criteria.md` that the question attaches.

## A question after your yes

A question that a task asks you after your yes to its criteria goes to your Inbox. When it is
more than a yes or no, it has these parts:

1. What you agreed, in one line.
2. What the task found, as one case in numbered steps, with real names and values.
3. A chart where the logic branches.
4. Each option, with what you see after it.
5. The guess of the task, with the reason.
6. What waits for your answer: a part of the work, or the whole task.

Lem refuses a question that does not have these parts. It does not check the chart and the
reason: the agents add them. The task continues with the work that
does not wait for your answer. When your answer makes a part of the work wrong, the task repairs
it, and its report says so.

## When you do not answer

While a task runs with you, Lem takes no option for you. A question waits in its one place until
you answer it, and only the work that needs the answer waits with it. The scheduled night opens a
[night task](night.md). It does not wait for you at the interview or the criteria: it approves
its own criteria without you.

## When you go away

Five words let tasks go on without you, and bring them back to you:

- **"go alone"**: one task goes on without you from now, at any stage. Each question of the task
  that waits for you ends. Its page closes, or it goes out of your Inbox with a line about your
  word. A note on the criteria that you wrote before the word keeps the question of the criteria
  until the task reads your note. When your note changes a criterion, the task changes the
  criteria before it approves them. The task takes the recommended option, and Lem records it as
  a decision of Lem's. A question with no
  recommended option takes the guess of the task. Lem sends no later question of the task, and
  takes its option the same way. The personas read the criteria, the ladder settles each
  criterion that they flag, and Lem approves the criteria. No criteria page comes to you. The task
  goes on to a pull request. The merge is yours, also when the pull request is green. Near its
  top, the pull request says "It ran without the owner from" and the time. The decisions of the
  pull request list each option that Lem took for you. Each decision that the task took without
  you shows who took it and why, for example "by Lem".
- **"go alone, plan only"**: the same, but the task stops after its plan, with one message in the
  thread of the task. The message starts with "Build" and "Drop" and a short summary of the plan.
  Then it gives each option that Lem took for you. The criteria and the other decisions are in
  closed folds, and the message attaches the plan. Answer "Build" or "Drop". When you
  say "go alone" on the task later, Lem removes this stop, and the task goes on to a pull request.
  When you say "go alone, plan only" again, the stop stays. When you open a task with "plan only",
  a later "go alone" does not remove that stop. On the fast track, or after the plan is committed,
  this word works as "go alone" if the task has no stop.
- **"with me"**: the task asks you again. The options that Lem took stay, and the merge stays
  yours.
- **"busy"**: each task on this computer goes alone, in each repository of the board, and on each
  computer [joined to the board](two-computers.md#two-computers-one-address). A task that you open while
  you are busy starts alone. A ticket or an item that another person wrote waits for your yes to
  its criteria until you say "go alone" on that task. The board shows "You are busy since 08:00."
  If Lem cannot take the question of a task, Lem tells you the task and the reason. A reason can
  be that your Inbox does not run. The task keeps its row in "Waits for you". While
  you are busy, the board server tries the task again each time it looks at your Inbox. At the
  first try that your Inbox answers, the task goes alone and its row goes away. After "back",
  the question stays yours.
- **"back"**: each task that went alone only because you were busy asks you again. A task with
  its own "go alone" stays alone until your "with me" on it.

Type the word in the session of the task. Or reply with only the word in the thread of the task
in your Inbox, also when no question waits there. In any session, type `/lem go-alone <task>`,
`/lem with-me <task>`, `/lem busy` or `/lem back`. A reply of "busy" or "back" in the thread of
any task acts on all tasks.

A circuit breaker, a plan to read and a merge that is yours still come to your Inbox. When the criteria
were approved without you, the pull request is not green. After a merge of the task started,
"go alone" changes nothing, and Lem tells you so. A task that ended can leave a choice in your
Inbox. "go alone" and "busy" take no option of it, and the choice waits for your pick.

An example:

1. At 08:00 you type `/lem busy`. export-notes-in-order is in its interview.
2. Its question "Keep an empty cell for a missing note?" waits in its session. Lem takes "Yes",
   the recommended option, and records it as a decision of Lem's.
3. At 08:05 you reply "go alone" in the thread of gift-note-in-export.
4. At 12:00 you type `/lem back`. The next question of export-notes-in-order comes to you.
   gift-note-in-export goes on without you.

## A decision in doubt

The build takes each decision in doubt up a ladder, until one level settles it:

1. **The question gate**: a test, a rule or one of your [rulings](settings.md#paths) settles it.
2. **The personas** vote: agents answer as each person that the decision affects.
3. **The dialectic**: two agents argue for and against the option with the most votes.
4. **Two experts** answer: the latest Anthropic Fable, and the latest OpenAI Astra through Codex.
   Without Codex, one expert answers alone.

The task takes the pick at once. A pick of the gate or the personas keeps the pull request green.
A pick of the two experts keeps it green when both experts chose the same option. A pick of
experts of one lab also keeps it green, for example of the one expert without Codex. The pull
request then says that one lab settled it. Set `branch.one_lab = "owner"` in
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
[your Inbox](phone.md#answer-from-the-inbox). The message puts the decision first:

1. The question "Help, Park or Drop?". Each answer says what happens next.
2. The options and the recommendation of the document.
3. Closed folds: each other part of the document, for example "Today and after", "The case that
   broke" and "The root cause".

<img src="assets/screens/breaker-message.png" alt="Breaker 1 of board-row-shows-owner in the Inbox: the question Help, Park or Drop, the table of the options, the recommendation, and five closed folds" width="430" height="1399">

*A breaker in the Inbox at the width of a phone. Look at the three answers above all other text,
and at the folds under the recommendation. The picture shows demo data.*

Answer in its thread in the Inbox, or type your answer in the session of the task:

- **Help**: you talk it through with the session of the task, and the task goes on from what you
  decide. Your words go to the agent of the task, and the talk starts from them.
- **Park**, or `/lem park <task>`: the task stops and keeps its branch, and nothing is merged. The
  worktree, the branch and the files stay.
- **Drop**, or `/lem drop <task>`: the task ends, and nothing is merged. The worktree goes, and the
  files and the commits of the branch stay.

`/lem resume <task>` opens the talk again after a park or a drop. After
[`state.keep_days`](settings.md#state), Lem cannot resume a dropped task: type `/lem` and its
request to start a new task.

When your help changes a criterion, Lem asks you one short question about that criterion only.
For example: "Before: The row shows the owner. After: The row shows the owner's name. Yes or No?"

- Yes: the new text stays.
- No: the criterion gets its text before the change again. Then the session asks you what the
  criterion must say.

The question comes where you gave your help: as a line in the session, or in the thread of the
task in your Inbox. "go alone" and "busy" do not close it. Until you answer, only the work that
needs that criterion waits. While the question waits, the pull request says that you did not
confirm the change.

## A plan to read

When you ask for the plan only, the task stops after its plan. You ask with
`/lem <request>, plan only`, or with ["go alone, plan only"](#when-you-go-away). The plan comes to
the thread of the task in your Inbox as one message. The decision is first:

1. The question, with two answers. **Build**: builders start on the branch of the task.
   **Drop**: the task ends, and nothing is built or merged.
2. A short summary of the plan by the lead. It tells what the plan builds, and its number of
   tasks. It tells if the plan gets the full review before the merge. A chart shows where the
   plan branches.
3. When the task went alone: each option that Lem took for you, and then the approved criteria
   and the other decisions in closed folds.

The message attaches the plan. Answer "Build" or "Drop" in the thread, or type "build it" in the
session of the task.

<img src="assets/screens/plan-message.png" alt="The plan of export-notes-in-order in the Inbox: the question with Build and Drop, the summary with its chart, the options that Lem took, two closed folds and the attached plan" width="430" height="1315">

*The plan of a task that went alone, in the Inbox at the width of a phone. Look at Build and Drop
above the summary. The picture shows demo data.*

## A merge that is yours

The merge question comes to your Inbox with the merge agent's review, the explainer page of the
change and the pictures of the task. [The board on your phone](phone.md#answer-from-the-inbox)
tells what the message holds. To read the diff of the pull request and put notes on its lines,
type `plannotator review PR_URL` in a terminal. `PR_URL` is the address of the pull request. A
merge that the merge agent makes sends you no message. The weekly digest tells you about it.

## What Lem tells you

Two messages in your Inbox ask you nothing:

- **The weekly digest.** On Monday at 08:00 local time, the board server of each computer sends
    one message for each repository. When the server does not run at 08:00, it sends the message
    when it starts. The message lists each task that merged on that computer since the last
    digest. Each line gives the pull request, who merged it and how, and why from the read of the
    merge agent. Its last line is about the tasks that waited on a question of yours after your
    own yes to their criteria. It gives how many, the length of each wait, the task with the
    longest, and how many waited past 30 minutes:

    > 3 tasks waited on a question of yours after your yes: 12 min, 50 min, 6 h; the longest in
    > gift-note-in-export; 2 past 30 minutes.

    A week with no such wait has the line "No task waited on a question of yours after your
    yes". A week with a wait and no merge sends the digest with that line alone. A week with
    neither sends nothing. The first time that the server looks at a repository, it sends
    nothing. The next digest then lists the merges since the Monday 08:00 before that look.

- **The proposals.** After its reviewer agent, each [retro](night.md#the-retro) sends one
    message for each night and retro whose proposals all have a verdict. The message attaches a
    file: each proposal, the verdict of the reviewer agent, and the Backlog item that the proposal
    became. Put a note on a line of the file. The note goes to the item of that proposal on the
    board, and the next retro reads it. A note starts no task and drops no item.

## What waits for you

Type `/lem` for the board and one list. Each task that waits for you is one entry, with its
things under it. A question that a task asks after your yes is not on the list: the Inbox shows
it.

The most urgent thing comes first: breakers and stopped sessions, then questions and other waits,
then plans to read, then merges. In a group, the oldest wait comes first.

A task is on the list only while it waits for you: not while its session works on your answer.
A careful change that the merge agent merged is not on the list. It is in **Done**, and its
Overview shows the review of the merge agent.

What the [night and the retro](night.md) propose is not on the list. Each
proposal that passes a reviewer agent waits in the board's
[**Backlog**](board.md#the-reviewers-items), and [a message](#what-lem-tells-you) tells you about
it.

The board shows the same list in its view **Waits for you**. Click a stack to show a row for each
thing. Click a row to go to the session of its task.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/screens/task-dark.png">
  <img src="assets/screens/task-light.png" alt="A task on the board, with the merge review first on its Overview" width="1440" height="900">
</picture>

*A task on the board, on its Overview. The picture shows demo data.*

## The words of the pages

The pages and the messages of Lem use these words:

- **Test reader (persona)**: an agent that reads the criteria as one person of the cast of your
  project, and tells what is not clear.
- **Flag**: a criterion that a test reader finds not clear.
- **Code check**: agents read the criteria against the code before your yes, and look for obstacles.
- **Obstacle**: a fact of the code that can stop a criterion as it is written.
- **Card**: a short part of the page for one flag or one obstacle, with two options and their cost.
- **Lem's read**: the option that the session of the task thinks is best. Lem does not act on it
  without your answer.
- **Fold**: a closed part of a page or a message. Click its title to open it.
- **Breaker**: the circuit breaker. It stops one task and asks you how to continue.
- **Help**: you talk the breaker through with the session of the task, and the task goes on from
  what you decide.
- **Park**: the task stops and keeps its branch, and nothing is merged.
- **Drop**: the task ends, and nothing is merged.
- **Build**: builders start on the branch of the task.
- **go alone**: your word that lets one task go on without you, up to a pull request.
- **busy**: your word that lets each task go on without you, until you say "back".
