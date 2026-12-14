# How a task goes

The chart of the [Overview](index.md#how-a-task-goes) shows the whole path. This page tells each
step.

## One session at a time

`/lem` and a request opens the task, and Lem asks one line in your session, for example "Shape
footer-says-terms here or in a new session? (here/new)". On `here`, the shape runs in the session where you typed the request. On `new`, the shape runs in
an agterm session of its own. When the model of your session is not the model of the seat
`seats.session`, the line tells you to switch with `/model` first. Lem asks no line for `--auto`,
for the night, or in the session of a task: the task opens in a new session. A picture that you
paste with the request goes to the task too, in `.lem/state/tasks/<task>/media/`.

A task has one session at a time. On the standard track, Lem opens a new session for each phase:
the shape with you, the build, the landing. After a shape `here`, the next phase opens in a new
session, and your session keeps its name and stays open. If you close your session before the
shape ends, the task has no session: click its row on the board, and Lem opens a new session that
continues from the task's files. The fast track is one session to its merge; after a shape `here`,
its builder and its landing run in one new session. Say "hand off" for a fresh session at any
time. Inside a phase, the agent of the session compacts it at its own limit. Lem sets no limit.

## The first line

The session of the task, and the one where you typed the request, first say the type, the track,
and what you must do. The type is a Conventional Commits type such as `feat`, or
`question`, which commits nothing. In doubt, Lem asks one question, with its guess. The line ends
with "Wrong read? Say so here." Your own words correct it: "make it careful" makes the task careful
until its merge, and "take the standard track" gives it an interview. Lem says the change back in
one line.

## The fast track

The fast track is for one rule in your words, with no open question and nothing careful: a typo,
a rename, a version bump.

1. Lem writes the rule as one acceptance criterion, and approves it for you. When another person
   wrote the ticket, the criterion waits for your yes, except in a night task.
2. Before the builder starts, Lem asks one line: "I read this as one plain change, not careful:
   the fast track. Go? (y / n / careful)". "y" starts the builder. "n" gives the task the
   standard track. "careful" keeps the one builder and gives the change the full review. Its pull
   request is then not green, and you merge it. The approval of a ticket's criterion asks the
   same three answers in its line. An autonomous task asks nothing: it takes the fast track and
   not careful as decisions of Lem's. The pull request says each answer, and who gave it.
3. One builder makes the change. It writes a test only when the change can affect a
   [topic](#careful), or break a compatibility rule that your `AGENTS.md` names, and only when
   no test on the old code fails without the change, as the tester does on the
   [standard track](#the-standard-track). Otherwise, the criterion tells why it has no test.
   Before its first edit and its report, it finds the other open tasks on the same files, and its
   report names them.
4. The checks run. When they start, an agent that did not build the change starts to read it,
   and a builder starts a draft of the [explainer page](when-lem-needs-you.md#the-explainer-page)
   of the pull request. When the checks pass, the review takes that read and only examines what
   each test of the criterion printed. With no read of that run, the review reads the whole change.
   Then a builder makes the page, from the draft when the
   draft of that run is complete, and Lem opens the pull request. The page takes green or not green from Lem after the review, never from the
   draft. When a check fails, the fix starts at once, with no wait for the read or the draft. A
   read and a draft count only for the run of the checks that they started with, on its commit and
   its base: Lem does not use them after a failed check, also when the same commit runs again, or
   after a move of the branch.

When the request does not fit, the builder stops, and the standard track starts.

## The standard track

1. **Interview, if needed.** Its first three questions come before all others, each with Lem's
   guess. "Careful?" has the guess yes when Lem's read names a topic of what must never go wrong.
   Its context tells what careful adds: a talk on the plan before any code, and the full review
   before the merge. "Stop after the plan for your read, or build?" has the guess stop after the
   plan when the request sets a design, else build. A request sets a design when it adds a new
   data model, a new interface, or a first pattern that later code copies, such as a first service
   layer or a first use of a library. A test, a check, or a new column in an export that exists
   sets no design. The guess is stop also when your request said "plan only". "Brainstorm first,
   or the interview?" has the guess brainstorm first when your request names a result and no way
   to it, or a way where more ways are possible, and the guess interview when it names the thing
   to build ([The brainstorm](#the-brainstorm)). One answer, such as "yes", keeps the three
   guesses. You can change one in the same answer: "careful, and build". The pull request says
   your three answers. An [autonomous task](when-lem-needs-you.md#an-autonomous-task) asks none of
   them, and it has no brainstorm. When it has an interview, it takes the careful guess and builds,
   also when the request sets a design, and the pull request lists both as decisions of Lem's. A
   [night task](night.md) or another autonomous task from a complete request has no interview: its
   plan makes the careful decision, and the pull request lists the stop "build" as a decision of Lem's.
   Then the interview is a meeting about what the change is, if you need it, why, for
   whom, what it affects, and its load. Each question comes with its guess. The questions that are ready at one time come together.
   Lem asks for the load figures that are missing, for example rows or requests and how fast
   they grow. A change with no load gets "No load" and the reason. Lem keeps the load with the
   acceptance criteria.
   If you name a library or an approach, the plan uses it.
   When your code already does a similar thing, the first guess about what the change affects
   points to that code. It also points to what changed there before, for example a revert. Your
   yes makes the plan build the change the same way. When Lem does not ask that question, or asked
   it before it found that code, Lem asks nothing more. A question that you already see keeps its
   guess. The agent that writes the plan then reads that code in the report of the scout, the
   agent that reads your code during the interview. In an autonomous task, Lem records its
   guess. Your approval makes a guess a direction for the plan.
2. **Acceptance criteria.** Each is a rule in plain words with one real example. A criterion gets
   a test only when its change can affect a [topic](#careful), or a compatibility rule that your
   `AGENTS.md` names. An example of such a rule: an older release still reads what
   a new release writes. Before the tester writes that test after the code, it removes the lines
   of the change in a temporary copy of the branch, and runs the tests there. When a test that
   is already on the old code fails, the criterion gets no new test. Its line is then
   `- no test: caught by NAME`, and Lem keeps the removal as a patch file. Each other criterion
   has the line `- no test:` with its reason, for example
   `- no test: a layout of the board, no topic`. The review then proves it.
3. **The personas read them**, as each person that the change affects. When each criterion
   names only you, the personas do not read them, and Lem asks you nothing about it. Before your page
   of the criteria, the session says so in one line, and you can ask for the read.
4. **Agents check them against the code.** After an interview, agents read the criteria and the
   code at the same time as the personas. The seats of `seats.experts` that can start on your
   computer do the check, two at most, each alone. With the default seats and Codex, they are
   two model families. When fewer than two start, the [fallback seat](settings.md#seats) does
   the second check, if no agent that started holds that seat and its agent can start. Otherwise,
   one agent does the check, and your page says so.
   When no agent can start, nobody does the check, and the session says that too. The agents find obstacles. An obstacle is a criterion that the code cannot
   keep, or two criteria in conflict. It can be a load that the design cannot hold, a part
   that nobody named, a step that you cannot undo, or a careful topic. They make no plan. Your page shows one line of the
   check: "Reachable as written", or each obstacle that stops a criterion, with its place in the
   code. A closed fold has each obstacle and their short guess of how to build the change. An obstacle is not a
   question: you change a criterion, or you give your yes. The page waits for the agents for 8
   minutes at most. Then it says which agent failed, and why.
5. **Your yes, if needed.** If you are present, an interview, a disputed criterion or a request
   from another person needs your yes. Lem can build your complete request without a wait if the
   personas agree. A [night task](night.md), and a task that you open with
   [`--auto`](when-lem-needs-you.md#an-autonomous-task), go on without your yes.
6. **The plan.** A short plan goes to `docs/plans/`, and a new builder makes each part. The brief
   of each builder names the other open tasks on its files. The builder writes only code in its
   own part and tells where the changes meet, and the
   [details of the pull request](pull-request.md#what-it-says) name them. The tester writes
   the tests, and the writer writes the documents. The
   [ladder](when-lem-needs-you.md#a-decision-in-doubt) decides each choice, and asks you nothing.
7. **The polish pass.** A new builder removes leftovers. Outside the task, it fixes a wrong
   comment, docstring or sentence of a document. It files each defect over the bar in
   `docs/backlog/`, and writes each defect under the bar as a line with its reason
   ([what Lem saw outside the task](pull-request.md#what-lem-saw-outside-the-task)).

A ticket or a backlog item that already says what you want skips the interview. Say "interview
me" to get it.

## The brainstorm

A brainstorm is a talk before the interview. A fresh agent reads your code, wider than your
request, and asks you about the result that you want. Then it shows you two to four ways to that
result, from the cheapest to the largest. "As you asked" and "do nothing" are always two of them,
and one or more ways are a different type of change. You pick one. The interview then asks nothing
that the brainstorm answered, and the plan follows your pick.

Lem offers it only in a task that runs with you on the standard track, as the third of the first
questions of the interview. The fast track, a [night task](night.md) and an autonomous task have no
brainstorm. To skip it, answer "interview". To stop it early, say "just build it".

What it costs:

- One more agterm session beside the session of the task, `<task> · brainstorm`. The session of
  the task tells you in one line that the task waits for you there, and agterm marks that session
  as waiting.
- The model of the [`brainstorm` seat](settings.md#seats), `claude/fable:high` by default. The
  question names the seat of your settings.
- Some minutes of talk. This is a guess, because no run measured it. The board counts these
  minutes as part of the interview.

The ways go to the thread of the task in your Inbox, and the thread shows over the session of the
brainstorm. Answer there, at the Mac or on your phone.
After your pick, Lem closes that session, and the interview goes on in the session of the task. When you pick "do nothing", Lem asks `Drop <task>, as your pick says?
(y/n)`. The pull request names your pick and each way that you refused, with your reason.

The brainstorm writes no file into your repository. Its record, `brainstorm.md`, is in
`.lem/state/tasks/<task>/`, which git does not see.

When the agent of the seat cannot start, for example because your account cannot use its model,
the brainstorm starts one more time on the [fallback seat](settings.md#seats), if that is a Claude
seat and not the same seat. Its first line tells you which model runs it. Without such a seat, or
when the fallback also cannot start, the session of the task tells you in one line that no
brainstorm can run, and why, and the interview continues. The pull request and the task panel of
the board show the fallback that ran it, or that no brainstorm ran, with the error.

Outside a task, `/lem brainstorm <request>` starts a brainstorm in the same session, on the model
of that session. After a `/lem` in a session, "let's brainstorm this" also starts it. It shows its
record in the conversation, and writes a file only where you tell it.

## A bug or a question

An investigator looks first at a question, and at a bug whose cause your words do not show. It
writes a test that fails, and finds the cause. The fix keeps that test only when the bug can
affect a topic or a compatibility rule, the same rule as for a criterion. Then:

- one rule removes the cause: the fast track;
- the fix needs more: the standard track, with an interview that starts from the cause;
- no bug: Lem explains what the code does;
- no way to reproduce it: Lem asks for one more fact;
- a question: an answer, and nothing merges.

## Careful

Your settings list what must never go wrong as topics, such as "a customer is charged the wrong
amount". A change that can affect one is careful, also in doubt. Every reviewer reads a careful
change. Your "not careful" in the interview takes off the read of your request. The plan and the
review still read the change against the topics. When one of them finds a topic, the task is
careful, and the pull request says your answer and why the task became careful. The merge agent merges it when it finds it right, as any green change
([The merge review](merge.md#the-merge-review)). Then you read it after the merge.

## The checks and the review

The checks run your test commands. Each test of a criterion must pass on the branch and fail on
the old code. The reviewer reads what the test printed on the old code and on the branch. It
says if the test ran on the branch, and if it failed on the old code because the change is
absent. For a criterion with no test, the reviewer reads the change against your topics and your
compatibility rule, not only the words of the reason. Then it writes the evidence that it read:
the pictures before and after the change, a run that it made, or the lines of code. For the line
`- no test: caught by NAME`, the reviewer applies the patch file in its own temporary copy of the
branch and runs NAME. NAME must pass on the branch and fail on the patch.
The reviewer also finds each place where your tests got less
strict, in any language, and says if its reason holds. The review is as large as the change, on
either track: one read for a short and simple change, more reviewers for a larger change, and
the full review for a careful change. A reviewer marks each finding as a must-fix, a should (worth a fix) or a nit
(a small point). A builder fixes the must-fix findings. A landing usually allows two review rounds. Then Lem opens
[the pull request](pull-request.md). When three rounds in a row find a must-fix, also across a new
start of the landing, the task [stops for your answer](when-lem-needs-you.md#the-reviews-stop).
Each Repair answer permits one more fix and review round.

While a review round runs, the row of the task in the sidebar of agterm shows the progress bar of
revmux. The round runs in an overlay of the session of the task. The overlay stays hidden and does
not take the focus. To read the log of revmux while the round runs, show the hidden overlay of the
session in agterm. When the round ends, the overlay closes and the bar goes. When agterm cannot
open the overlay, for example because a page shows over the session, the round runs with no bar,
and the review file says why.

The pull request says green or not green. Green means that nothing blocks the merge. It does not
mean that the review found nothing.

A reviewer marks a confirmed secret as a must-fix in every round.

In the first round, each other finding is a must-fix only when one of these is true:

- it breaks an acceptance criterion that you approved;
- it can affect a topic of your list of what must never go wrong,
  [`flow.topics`](settings.md#flow);
- a person meets the defect in the normal use of the change. For example, the board cuts its
  cards at the width of a phone;
- a test got less strict, and its reason does not hold;
- the test of a criterion does not prove its criterion;
- a criterion has no test and no `caught by NAME` line, but its change can affect a topic or your
  compatibility rule;
- a criterion has the line `- no test: caught by NAME`, but NAME does not fail on the patch. The
  criterion then gets a new test;
- a criterion about what a person sees has no test and no pictures, and no `No picture:` line
  tells why;
- the evidence of a criterion with no test shows that the change does not do what the criterion
  says.

After a builder's fix, the next round reads the lines that the fix changed with the same rules. In
the other lines, a new finding also blocks when one of these is true:

- it stops the fix;
- it breaks a criterion, or it can affect a topic of your list;
- it is a test that got less strict with no good reason, or a test that proves nothing;
- it is a criterion with no test that the list above makes a must-fix.

Each other finding is a should or a nit:

- A should is worth a fix, but it never blocks. It is a line in the details of the pull request,
  green or not green. When it is [over the bar](pull-request.md#what-lem-saw-outside-the-task),
  the line names its item in the backlog, or the commit of the branch that fixed it. A defect
  that occurs only when a person clicks two times in the same second is a should.
- A should can also be a test that the branch adds for a criterion that can affect no topic and
  no compatibility rule. It is not a line in the pull request. The landing deletes only that test
  and the imports and helpers that only that test used, and puts the `- no test:` line in its
  place. When the review found no must-fix, the checks run
  again, but no new review round runs. That should alone does not make the pull request not
  green.
- A nit is a small point. The pull request only counts the nits.

The reviewer decides what the normal use is and if a reason is good. Its review file names the
case of each must-fix. The fix and the next round run without you. When a must-fix stays open
after the last round, the pull request is not green.

## Many tasks at once

Many tasks build and land at the same time, and Lem merges one at a time. Your computer has
places for the checks of the landings. It has other places for the test runs of the tasks'
agents. Each count is [`load.slots`](settings.md#configlemmachinetoml), 1 by default. The runs
of each kind wait in one line for all projects on your computer. A run starts when it is first
in the line of its kind and a place of its kind is free. When a place frees, the first run that
waits for it starts in less than one second. This is also true when the run that held the place
stopped with `kill -9`. If the run that waits does not see the free place, it looks again within
15 seconds. The load of your computer does not decide when a run starts. With `load.slots` set
to zero, Lem counts no places, and each run starts at once.

A landing holds its place until its checks end. A test run that an agent starts holds its
place until it ends or until its time limit of 30 minutes. At the limit, Lem stops the run, and
its place is free. A `lem fence` run then stops each process that it started and fails with
exit 124. A `lem criteria red` run starts no other command and gives a refusal with exit 1, and
no test of that run proves its criterion. A test run in
Lem's own checks has no limit of its own. A test run and a landing can wait for the same serial
lock. If a landing holds a place when it waits for that lock, it lends the place to the next
landing. When the lock and a place are free, it takes both before the landings that wait.

A command of a task's agent that starts with an entry of
[`checks.tests`](settings.md#checks) runs as `lem fence -- COMMAND`, which takes a test run's
place. This is also true in your own session while the shape of a task runs there (`here`).
`lem criteria red` also takes a test run's place while it runs the tests of the criteria. Other
commands, and tests in your other sessions, start at once.

The board starts a queued task only when no Lem checks or test runs wait on your Mac.
This includes all projects. A run waits for a free place or for its turn.
A queued task also waits while a session on your Mac [waits for the plan limit](board.md#the-plan-limit).
If test runs that do not end hold all the places, a run behind them waits, and so does a queued task.
At 30 minutes, Lem stops each of these runs, and a stop takes some seconds.
The run that waits takes the free place at its next check, and the board starts the queued task at its next check.
Your own start of a task does not wait for these runs.
Until the board starts the task, its panel says "It starts when no checks or test runs wait on this Mac".
If the start fails, the panel shows the cause. If a hold stops the start, the panel shows that hold.

## What the agents of a task can do

In the session of a task, a hook of Lem reads each shell command and each change of a file by an
agent before it runs. The hook refuses these acts, and tells the agent what to do instead:

- a push or a merge on GitHub: Lem pushes the branch of the task itself;
- a change of a file in your main checkout or in the worktree of another task, or of a record of
  Lem in the folder of the task;
- a git command that changes your main checkout or another worktree, or a branch, a tag or a
  worktree that is not of the task;
- `git stash`, because all worktrees share one stash;
- a rebase that also moves your other branches: `--update-refs`, or `rebase.updateRefs` in your
  git settings without `--no-update-refs`;
- a command in your name from an agent that the session starts, also with your words. This
  includes a builder, a tester, a writer and an agent that your project defines. Only the session
  runs a command in your name.

A builder, a tester or a writer on Codex starts with no hooks. Its sandbox limits where it
writes ([How each job runs](codex.md#how-each-job-runs)).

Lem does not check your own commands, or a session that holds no task. The hook does not check a
file that a shell command writes, such as `sed -i` or `cat >`. When the hook fails, it still
refuses a command in your name from an agent that the session starts. It lets each other act
continue with a warning to you and to the agent. When Claude Code stops the hook at its time limit
of 5 seconds, the act continues with no warning. This is the one case where the hook does not
refuse a command in your name from an agent that the session starts.
