# The pull request

Lem opens each pull request on GitHub, the one way a task lands. [The merge](merge.md) tells what
comes after.

## What it says

The pull request starts with the decision: green or not green, each reason for "not green", and
what you must do. An [autonomous task](when-lem-needs-you.md#an-autonomous-task) has the GitHub
label `autonomous`. In it, the line "Autonomous: it ran without the owner from its start; the merge
is the owner's." comes before green or not green. Under green or not green, the pull request of a
part of a feature names the feature, the branch `feature/NAME` that it merges into, and each other
part with its status. If the plan has more than seven tasks and Lem did not split it, a line there
says why. After a clean rebase, the last line of this part is "The explainer page stands.",
with the commit that the page was made for, or "The explainer page is new.", with the reason (see
below). After a builder repaired a conflict with the base, the last line can start with "The page
carries over from", with the commit before, the files of the conflict and the parts of the page
that the builder made again. Then come the results in five lines or fewer. Their checks line
gives the result of the newest run of the checks and the commit that it ran on, as "the checks
passed on `d43245714`". When the checks refused the change, the line gives the reason. When a
command failed, the line names the command and its exit, as "`make test` failed with exit 1".
When all passed, the line names each command. Under the line, the last line of each command that
failed, else of the last command, is whole in a closed fold. Then come the path of each explainer
page of the task from the root of the repository, and the line `Issue: #42` of a task from a
[GitHub issue](tickets.md). Then comes the part "Criterion tests the base broke", only when the base
broke a test (see below). Last come two closed folds, with one line
for each decision. The fold "Decided without a person" holds each decision that you did not make,
with who made it, what it picked and why. In an autonomous task, it holds each choice that Lem made
without you. The fold "Decided with the owner" holds your answers: careful or not, the track of the
fast track's line, the stop after the plan or build, the brainstorm or the interview, and the pick
of a brainstorm with each way that you refused. A decision that is taken for you after the pull
request opens gets its line in its fold at once.

The pull request holds no other text. The details of the pull request hold all the text: your
request, each criterion test that the base broke with its diff, the acceptance criteria with their
tests or the reason for no test, the checks (your test commands, each with its result and its
last line in a closed fold), each decision with its story, and the notes of the build. The checks
also list each obstacle that agents found in the criteria before your yes. Lem keeps the details in the folder of
the task as `pr-details-ROUND-DIGEST.md`, and the [merge agent](merge.md#the-merge-review) reads
them. `lem decisions list <task>` gives each decision with its story.

GitHub takes a pull request text of 65,536 characters or fewer. Lem does not send a longer text:
it gives the size and what to cut. When your own words on GitHub make the text too long, make them
shorter on GitHub. When the lines that Lem writes make it too long, the task
[waits for a release of Lem](when-lem-needs-you.md#three-points), and continues by itself after
it.

Before the pull request opens, a builder makes its
[explainer page](when-lem-needs-you.md#the-explainer-page) and one picture of that page. Lem does
not open or update the pull request without both. One comment of the pull request shows the
picture. In a public repository, everybody can see the picture.

When Lem proposes the pull request again for a new commit, a builder usually makes a new page and a
new picture, and a comment with the new picture replaces the old comment. After a clean rebase onto
a new base, the page and the picture of the commit before stay for the new commit when all of
these are true:

- git merges the commit before onto the new base with no conflict, into exactly the files of the
  new commit, and the diff of the change from its base has the same files and line counts;
- no review of the change ran after the page;
- the page tells the same: the verdict, the checks line, each criterion with its proof, each
  decision, what keeps the pull request from green and the notes of the build are the same;
- you got no merge question with a page of an earlier commit. A page after your last look starts
  with what changed since then.

Then no builder starts. Lem copies the page and the picture for the new commit, and the pull
request says "The explainer page stands.". Lem edits the picture comment, and posts no new comment.
When that comment is gone, Lem posts the picture again.
The comment then says that the picture was made for the first commit, and that it holds for the new
commit. When one of these is false after a clean rebase, a builder makes a new page, and the line
"The explainer page is new." gives the reason.

After a builder repaired a conflict with the base, the builder of the page starts from the page of
the commit before. Lem names the parts to make again, and the builder copies each other part word
for word. Lem names these parts:

- Today and After, and the files, always;
- the verdict, the checks line, or a criterion with its proof, when its text from Lem changed;
- the proof of a criterion, when the repair changed a file of its test;
- the decisions, when they or the notes of the build changed;
- what is still open, when its reasons or the notes of the build changed, or when a review ran
  after the page;
- what changed since your last look, when you got a merge question with a page of an earlier
  commit. This part comes first.

The page also gets the part "The repair". It gives each file that the repair changed, what the
repair kept of the change and of the base, and the commits of the base that changed the file. The
page never copies "Check your read", and it gets a new picture. The pull request then says, for example:

> The page carries over from `aaa111000`: a conflict with the base in `src/shop/export.py` was
> repaired in between, and the proof of criterion 3, Today and After and the files were made
> again.

The builder makes the whole page, and the pull request says nothing of the page before, when Lem
cannot tell what that page tells. For example, Lem kept no copy of the text that the page was made
from, or a commit that adds no item of the backlog came after the repair. A conflict of a feature,
which merges its base, also gets the whole page.

If the base moved after the checks, the pull request names the base commit of the checks. After
your approval or the merge agent's clearance, it says when Lem rebased the branch onto a new base
at the front of the [merge line](merge.md#one-merge-at-a-time) and ran the checks again, with the
same change. Then it says that Lem's server merges it with no new read and no question. It
names each run after your approval that was red or that refused the change: its commit, the
reason of a refusal, each command that failed with its exit, and the commits after it. The last
line of each command that failed is whole in a closed fold under it.

A new commit of the base can make the test of a criterion fail. When a criterion's test fails at
the end of the polish pass, Lem runs it again at the commit where the pass started. When the
checks find it red after Lem rebased the branch past the polish pass, Lem runs it again at the
last commit of the pass. A test that fails there too is a test that the base broke. A builder of
the landing repairs only that test, and it must still pass on the branch and fail on the old code.

When a part of the test moves into a new file, the builder adds that file to the test line of the
criterion. The part "Criterion tests the base broke" gives each such test with its criterion, its
command and the base commit. It also gives each file of the test, with the lines added and removed.
The details give the diff of these files from the base, and the merge agent reads the repair
against its criterion.

A pull request is not green when one of these is true:

- your tests got less strict, and the review did not agree with the reason of the builder or the
  [tester](flow.md#the-standard-track). For example, a test that is skipped, or a comment that
  tells a checker to skip a line. When the review agrees, the pull request stays green, and its
  details list the file with the reason and the review's word;
- the review left a must-fix after two rounds, or no reviewer answered;
- you answered Merge at [the review's stop](when-lem-needs-you.md#the-reviews-stop), and each open
  must-fix is an item of the backlog;
- the review did not say that a criterion's test ran on the branch and failed on the old code
  because the change is absent. For example, the test stopped before it ran, because a
  helper file was not there. Or the test was skipped on the branch;
- the base broke a criterion's test, and the test line of its criterion does not hold its
  command. When the review found that this test can affect
  [no topic](flow.md#the-checks-and-the-review), the landing deletes it, and this reason does not apply;
- a criterion changed during the build. You can clear this reason if you approve the revised
  criteria. Lem also omits this reason for a change you make through a breaker, after you answer
  Yes or No to that change;
- the [dialectic](when-lem-needs-you.md#a-decision-in-doubt) made a decision. The dialectic is two
  agents that argue for and against;
- the experts made a decision that they did not settle. With `branch.one_lab = "agent"` in
  [the settings](settings.md#branch), the default, experts of one lab settle it when they chose
  the same option, also one expert alone. The pull request then says "settled by one lab". With
  `"owner"`, only experts of two model families that chose the same option settle it;
- the lead made a choice that the ladder could not settle. The lead is the agent that plans the
  build;
- Lem approved the criteria without you, in a night task or in an
  [autonomous task](when-lem-needs-you.md#an-autonomous-task). The pull request says "approved
  while the task ran without the owner";
- the task holds a decision that an older release of Lem took for you when you did not
  answer. The pull request holds the document of that event;
- the personas did not answer, two times, when they read the criteria;
- the change brings the first checks into a project that had none;
- a task on the fast track turned out to be careful: it can affect what must never go wrong.

Smaller choices of an agent do not change green. The pull request lists the ones that matter.
Green usually lets you merge without your own read. A call from the merge agent still needs
your read.

## What Lem saw outside the task

The details of the pull request name each defect that an agent found outside the task, under one
of four headings. A defect is **over the bar** when a realistic input now confuses a user, breaks a
contract, loses work, damages data or costs money. A defect is also over the bar when you ask for
its item. An input is realistic when a record or a run shows it, or when it is the normal path of
a feature in use. A chain of rare conditions that no record shows is not realistic.

- **Fixed on the way**: a cheap defect: text that does not run, or a finding of a check that its
  next run shows fixed. Text that does not run is a comment, a docstring or a sentence of a
  document. An agent that already works on the branch fixed it in a commit of its own, whose
  message names the fix. A refactor is never cheap.
- **Filed in the backlog**: a defect over the bar. It is an item in `docs/backlog/` with
  `worth: later`.
- **Filed as not worth it**: an item with `worth: no` that a person wrote. Its last line can
  give the reason (`Decided against: REASON`). No agent of Lem files an item with `worth: no`.
- **Seen, not filed**: a defect that an open item holds, with the path of that item. Or a line
  that says why the defect is cheap. Or a defect under the bar: one line with its place, its
  title and the reason after `under:`, and the word of Jev at the end. Or a finding of the
  review whose item the branch removed, a should of the change too: its line ends with "fixed
  in this change by COMMIT", or gives your reason after `under:`.

A builder or the polish pass writes a line for a defect under the bar. Its title tells who meets
the input, how it occurs, what happens and what limits the harm. Jev reads the line only up to
`under:`. The reason after `under:` tells why the defect stays under the bar. The review
gives the same facts in the description of each new defect that it finds, and Jev reads that
description too. An example of a line:

> - `src/app/views.py:title`: a person who reads the page's HTML finds a `title` attribute that
>   repeats the column's name, and the page itself shows the name once; under: it confuses no
>   user of the page; Jev: 0.31

When the branch removes the item of a finding of its review, the landing stops before the pull
request (`item-gone`) until the session of the task does one of these:

- It puts the item back, with `lem land file <task> --again`.
- It names the commit of the branch that fixed the defect, with
  `lem land file <task> --fixed rN.M=COMMIT`. It asks you nothing for this.
- It records your reason that the defect is under the bar, with
  `lem land file <task> --seen rN.M --why "REASON"`. Before this, it logs your word as your
  decision.

Neither `--fixed` nor `--seen` writes an item. `rN.M` is the finding of the review, for example
`r2.1`.

**Left open** names each should of the review that the build did not fix: a finding that is
worth a fix, but no must-fix. Each line names an item, or says why it can wait. A should that
`--fixed` or `--seen` recorded is not left open: its line is under "Seen, not filed".

The bar is for Lem's agents only: an item that you write or ask for is always filed, and an
item that an agent files for you says `worth: later`. When the `worth` of an item does not agree
with the bar, the merge agent calls you. The merge agent also reads the commit of each "fixed in
this change" line, and calls you when that commit does not fix the defect. A line that your own
decision sets aside is your call, and the merge agent does not call you on it. Git holds
`docs/backlog/`, and ignores `.lem/state/backlog/`, the folder of the reviewer's items of the board.

## A second look by Jev

Before an agent files a defect, the Jev decision model names up to three items of the backlog
that can hold the same defect. The items that the branches of other open tasks add count too.
Lem gives each such item with its text and the task that adds it, so the agent reads it without
the branch of that task. When such an item holds the defect, the agent files no second item, and
the details of the pull request name that item and its task. When Jev is off, the agent reads the same list
itself.

Jev also reads one time each defect that an agent calls under the bar:

- A line under "Seen, not filed" in the report of a builder or of the polish pass: Jev reads it
  before the review starts. When Jev reads it as over the bar, the step stops one time. The agent
  files an item with `worth: later` for the defect and removes the line from the report, or keeps
  the line with its reason. The review gets the lines that stay, and files no second finding for
  such a defect, unless the review finds it over the bar.
- A defect that the review calls under the bar: `lem land file` gives it to Jev before its commit.
  When Jev reads it as over the bar, the defect gets an item with `worth: later` in that commit.
  When Jev reads it as under the bar, or does not read it, the defect gets no item, and its line
  under "Seen, not filed" shows the word of Jev.
- An item with `worth: no` that a person filed before the review: Jev reads it before the review
  starts. When Jev reads it as over the bar, the agent looks at it again. The agent changes the
  item to `worth: later`, or keeps `worth: no` and gives the reason in the item. The review then
  reads the item as it is.
- A line of the notes with `under:` that no step before asked Jev about: Jev reads it before the
  pull request. When Jev reads it as over the bar, the agent looks at it again and can change the
  line in the notes. A line that the notes copy from the report has a score of Jev already.
- An item with `worth: no` that no step before asked Jev about: Jev reads it before the pull
  request. An item that a person commits after the second review is an example. When Jev reads
  it as over the bar, the step stops one time. The item stays as it is.

So a score of Jev makes no commit after the last review, and the review covers the change that
the pull request shows. In the details of the pull request, the line of each defect under the
bar, of each item with `worth: no` and of each line of the notes shows the score of Jev.
[`[jev]`](settings.md#jev) tells what Jev gets, and how to stop it.

## The time and the tokens

The [merge review](merge.md#the-merge-review) of each pull request gives the time of the task and
the tokens that its sessions spent. The board shows the same on the task's **Timeline**.
