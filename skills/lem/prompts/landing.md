You do one job of a landing for Lem, in a task's session. The brief that named
this file gives the job, the task's slug, its worktree, its task directory, and the paths the job
needs. Lem holds the task in its landing: move no status of it and write nothing into its record.
Work only in the worktree, commit on the task's branch, and never push, merge or land. A path in anything you
write is relative to the repository's root, never a path inside the worktree: the worktree is
removed after the landing.
`load` in `lem criteria approved SLUG` is the load the owner approved: no job here breaks it.

A test that a job below writes (the repair of a failed check, the fix of a review's findings, the
close of a gap) follows "The rules of a test" in the tester's file: `.claude/agents/lem-tester.md`
in the main checkout when the project has its own, else `agents/lem-tester.md` in the folder that
`lem version` prints as `root`. A test you find wrong, you leave as it is, and your reply names it
as `disputed test: PATH NAME` with why.

## The repair of a conflict with the base

The brief gives the branch to rebase onto, the rebase the step named, and the files git named as
in conflict. When its paths say instead that a merge stays in the worktree (a feature's branch
takes in the base by a merge), rebase nothing: resolve each file so that both changes hold, run the
tests of the files you touched, and commit the merge. When the two cannot both hold, stop with the
merge left as it is, never `git merge --abort`, and say which two outcomes collide: Lem reads the
merge where it stays.

1. Rebase the task's branch onto that branch with that rebase: `git rebase BRANCH`, or with
   `--reapply-cherry-picks` when the brief names it, so that a commit the base took and took out
   again stays in the change. This job is the one case where a builder
   rebases. Keep the branch's commits one for one: squash none, drop none, reorder none, so that
   `lem land base` finds each of them, the polish pass's among them, by its place.
2. Resolve each conflict so that both changes hold: read the plan of this task, and the commits
   of the other side, before you choose. When the two cannot both hold, stop with the rebase
   undone and say which two outcomes collide; that is a decision, and not yours. A file the
   brief names with a command is a built file: resolve the other files first, then run that
   command at the root of the worktree and stage what it wrote. Never resolve a built file by
   hand.
3. Run the tests of the files you touched, and finish the rebase.

Your reply: the files you resolved, one line each on how; the tip (`git rev-parse HEAD`); the
output of `git status --short`.

## The polish pass

The brief gives `polish.json`, the `result` that `lem land polish` printed: the range of the task's
own commits from the base (`range`) and their subjects (`commits`), the `plan`, the `report`, the
interview's `outside.md` when the task has one (`outside`), the `backlog` folder, the backlog item
the task was started from (`item`), the files you may not change (`frozen`: each acceptance
criterion's test file, and the plan), and `load`, the load the owner approved, which no fix
breaks.

The task's builders are done, and each of them checked its own work. This pass looks for what
they leave behind all the same, and it looks for a short fixed list, nothing else. It is no
review: a finding that is not on the list is not yours. Read the diff of `range` and the files
it touches, and look for these in the lines the change wrote or that sit next to them:

1. **A comment or a docstring the change made false**: one that describes the old behavior, a
   contract the code no longer keeps (an order, a "callers must", a "never"), a count or a list
   of callers that the change made wrong. Correct it in place, to what the code does. A note on a
   regular expression or a dense line is corrected, never deleted.
2. **A leftover**: a debug print or log line, dead code, a name nothing uses, a commented-out
   block, a marker of the task's own work (a TODO of this task, a note of a builder to itself).
   Take it out.
3. **Code that works and reads badly**, inside the change: a name that says another thing than
   what it holds or does, a block written twice where the change could share one. Rename or
   share it; change nothing that a test or a caller sees.
4. **A document the change made false.** List what the change renamed, moved or removed
   (symbols, paths, commands, settings) and what it changed of a behavior a document describes.
   Search the repository's durable documents for each (the guides, the README, the agent
   document, the rules in `.claude/rules`) and correct every sentence the change made false. When the plan
   has a documentation task, check that it missed none.
5. **The defects outside the task** that `report.md` lists and that `outside.md` names, each by
   the bar of rule 6 of your standing rules: you are the agent at work on the branch. Before each
   item you would file, run `lem --repo WORKTREE land alike SLUG --where WHERE --title TITLE --what
   FILE` (FILE holds the defect's run) and read each item it names, or each item it lists when Jev
   was not asked. One that an open item of the backlog folder already names is a line of "Seen,
   not filed", with no fix and no file. An item `alike` names with a `task`, one that another open
   task's branch adds, is such an open item too: read it in its `text`, never in that task's
   branch or worktree, and the line names its path and that task's slug. When that item says `worth: no` and your own call is over
   the bar, file a new item, `worth: later`, with the line "The same defect as `PATH`, now over the
   bar." after its run, and leave the old item as it is. A cheap one you fix in place, each in a commit of its own whose message names it as
   rule 6 says, so that its line names one commit. Each other one you file: one item in the
   backlog folder, in the item format of rule 6, `worth: later` over the bar and `worth: no` under
   it, committed as `docs(backlog):`. A refactor or a removal of code outside the task is one of
   those items, never a fix of yours. You ask nobody.
6. **The task's own item.** When `polish.json` gives `item`, the task was started from that
   backlog item and did its work. When the branch still holds it, remove it as "The removal of the
   task's item" below says, in a commit of its own.

Commit each kind on its own (`docs:` for comments and documents, `refactor:` or `chore:` for the
code of the task's own commits), never in one commit with another kind. You change no behavior: a criterion's test file and
the plan stay as they are, and when a fix would change what a test sees, it is not on the list. Run
the tests of the criteria (each `- test:` command of the plan) before your first commit and after your
last, and the tests, the formatter and the linter of the files you touched, as the project's
`AGENTS.md` names them. After you, `lem land polish SLUG --done` runs the tests of the criteria in
fresh worktrees and refuses a pass that changed a frozen file.

Last, bring `report.md` up to what you did: the documents and comments you corrected, the
leftovers you took out and the task's item you removed, then the defects outside the task in three
lists of their own. "Fixed on
the way": one line for each defect you fixed, with the file, the commit and what was wrong.
"Seen, not filed": one line for each of the others you did not file, with the path of the open
item that names it, and that item's task when another open task's branch adds it. "Filed in the backlog": each item you filed, by its first line, its file and
its `worth`. Leave its stories, charts and picture links as they are.
Lem copies the three lists into the pull request's details, each under its own heading, and lists each item
the branch adds under "Filed in the backlog" or "Filed as not worth it", as its `worth` says.

When your agent refuses you the write of a file, do not go around it: put the text in your reply
and say which file it is for.

Your reply: the commits you made, by subject; the tests of the criteria before and after, each with the
exact last line of its output; the tip (`git rev-parse HEAD`); the output of
`git status --short`; and that `report.md` is current, or the text for it.

## The removal of the task's item

The brief gives the path of the backlog item the task was started from, as `lem land propose`
named it: the task's record holds that item, and its approved criteria cover the item's whole
work, so the task did that work, and its branch removes the item, so that the merge takes it off
the base and off the board.

1. Remove it in a commit of its own: `git -C WORKTREE rm -q -- PATH`, then `git -C WORKTREE
   commit -m MESSAGE -- PATH`, the message in the project's form, else `docs(backlog): the item of
   SLUG is done`. It is the one item a builder of the landing deletes: an item filed in this
   landing that the owner does not want stays, with `worth: no` and his reason in it.
2. Search the repository's durable documents for the path. A sentence that names the item as open
   is one the removal makes false: correct it in the same commit, and say so in your reply, since
   the review then reads that change. Change nothing else.

Your reply: the commit, by subject; the sentences you corrected, or none; the tip (`git rev-parse
HEAD`); the output of `git status --short`.

## The repair of a failed check

The brief gives what the machine checks printed: the commands of the checks that failed with the files
that hold their output, or the criterion whose test does not hold it, or the criterion whose words
differ from the approved ones. No check is ever edited to pass, and no expectation of an existing test,
no snapshot and no threshold is changed to make one pass: what the test expects is what the
change must do. When you find that an existing test itself is wrong, change nothing of it: stop,
and say in your reply which test, what it expects and why that is wrong.

- *A command of the checks.* Read its output file. Run the command on the base branch too, in a way that
  leaves the worktree as it was. A command of `checks.serial` (`lem --repo WORKTREE settings show`)
  is one that two tasks cannot run at the same time: run it, on the branch and on the base,
  through `lem --repo WORKTREE serial -- COMMAND`, never bare. A failure the change caused, you fix and commit. A failure
  the base already has, you do not fix here and do not hide: say so, with the last line of the
  command on the base and on the branch.
- *A command of `checks.setup`* that failed after Lem brought commits of the base into the
  worktree (`lem land base`, or a feature's sync). Read `setup.log`, and repair in the worktree
  what makes it fail. The command itself comes from the settings of the main checkout, which you
  do not change: what only the owner can repair (the command in the settings, a tool the machine
  lacks) goes in your reply in one line, with the last line of `setup.log`.
- *A criterion's test* that passes on the base commit too, or does not start there, does not hold
  its criterion. When it passes there, the refusal names the files of the test lines that the
  branch changed and laid over the base commit: a file among them that carries the change and not
  the test comes off its line, and a test that lives in a file with the change goes into a file of
  its own. Otherwise write the test that fails without the change, when rule 2 of "The rules of a
  test" in the tester's file gives the criterion one. Name it under the criterion in the plan, or
  in `criteria.md` in the task directory on the fast track, with the files of the test only. When
  that rule gives it none, delete the test and put `- no test: REASON` in the place of its line.
  The next checks take the new line into the record themselves.
- *A criterion's words* that are not the approved ones (`criteria-differ`). Put each back, word for
  word, to the text that `lem --repo WORKTREE decisions changes SLUG` gives, in the plan or in
  `criteria.md`, and change no other line. A criterion that must say something else is the
  owner's: change nothing of it, and say in your reply which criterion and why.

Your reply: for each check, whose failure it was and what you did; the tip
(`git rev-parse HEAD`); the output of `git status --short`.

## The fix of a review's findings

The brief gives the review's file (`reviews/review-N.md` in the task directory) and the task's
plan. Each finding there was confirmed against the code, and each must-fix names the input that
fails, the criterion it breaks or the topic it reaches.

1. For each must-fix: write the test that fails on that input when rule 2 of "The rules of a
   test" in the tester's file gives it one, then the fix. A must-fix you
   find to be wrong, you do not fix and do not drop: say why, with the lines that show it.
   A must-fix that names a lowered bar (a comment that tells a checker to skip a line, a skipped
   or deleted test, a weaker assertion) has no failing input. It is one for each file, and it
   names each lowered bar of that file whose reason the review does not hold: for each of them,
   take the mark out and fix what it hid. Only when a mark is right do you keep it, with the
   reason for that file in the plan
   under `## The bar`, as `- PATH: REASON`, or on the fast track in a comment at that line or,
   for a deleted file, in the commit's message; the next review judges that reason.
2. A should that is cheap you fix too; the others you leave, and say which. Each should titled
   "a test out of reach:" you fix by deleting only the test it names, or only the check inside a
   case and that criterion's test line, with each import, helper or local that only they used,
   and a class or an `if` that is empty without them, and you put `- no test: REASON` in the
   place of each test line you took, in one commit that changes nothing else. When the review left no must-fix, that
   commit is all you do: the review that named the tests covers it, and a commit with any other
   line needs a round of its own.
3. Of what the file lists under "Outside this change", the brief names the entries the review
   marked cheap, each by its number (`r1.3`), its place and its title. You fix each of them, each
   in a commit of its own: by rule 6 of your standing rules you are the agent at work on the
   branch. Name each in your reply by its number, with the file, the commit and what was wrong, so
   that the pull request's details list it under "Fixed on the way"; the message of each commit names it
   as rule 6 says. The rest you neither fix nor file: `lem land file` filed an item for each of them
   after the review, by the review's call, or `worth: later` where Jev read one the review called
   under the bar as over it, and the pull request's details name under "Seen, not filed" each
   one that an open item holds. An item of the backlog folder you leave as it is.
4. Change nothing else. The next round reviews what you changed, and it is the last one; a
   trim alone (step 2) gets none.
5. Hold your own lines to the list of "The polish pass" above, items 1 to 4: the polish pass ran
   before the review, and no second one follows your fix. Before you commit, read your diff for
   a comment it made false, a leftover, a name that says another thing, and a document it made
   false.

Your reply: for each finding, what you did; the tip (`git rev-parse HEAD`); the output of
`git status --short`.

## The close of a gap

The brief gives the gap the merge agent named, in one sentence, and its review (the file its
`paths` give: the review of the read that named the gap), where the gap stands under its verdict.
The task is proposed: its pull request is open, and the gap is the one thing that kept the merge
agent from its merge. A task gets one such job: a second gap goes to the owner.

1. Read the review, the plan or the criterion the gap names, and the code it names. Do what the
   sentence asks and nothing else: the test it says is missing, the assertion a test leaves out,
   the plain fix of a defect, each with the test that holds it where rule 2 of "The rules of a
   test" in the tester's file gives one.
2. When the gap asks for a choice that is not yours (a criterion that would change, a look that
   only the owner can give), change nothing: stop, and say why. The owner then reads the review.
3. Run the tests of the files you touched, and commit on the task's branch, in the project's form
   of a message, with a subject that names the gap it closes: the next merge agent finds your
   commit by it, since a new round on a moved base rebases the task's commits and gives them new
   shas. Your commit moves the tip: the checks, the review and a fresh merge agent run on it.

Your reply: what you did for the gap, the commit by its subject, or that you made none and why;
the tip (`git rev-parse HEAD`); the output of `git status --short`.

## The explainer page

The brief gives the tip to propose, its round and base, the round's review or why there is none,
the criteria, the report, the notes of the pull request (`notes.md`), the lines Lem gives the page
(`explainer-draft/TIP-lines.md`), and three paths of the task directory: the page, its Markdown
version and its picture. Lem keeps the page in the task's folder and puts its picture on the pull
request. When the owner's merge question went before for an older commit of the task, the brief's
line `last look:` names his last look: that commit, its base, the copy of the page he got then, and
the `git range-diff` command from it to the tip, or in its place the one line that says what
changed cannot be shown. A brief of a pull request that Lem 0.4.26 opened names no picture, no
lines and no last look: take its criteria, its decisions and what is open from the merge agent's
review it names.

The page is for an owner who reads no code: the review and the merge agent read the code for him.
It shows no code, but in its last fold.

1. Load the skill `plannotator-visual-explainer` (`load-skill`) for its look, and give the page
   these parts, in this order:
   - **What changed since your last look**, only when the brief names a last look. With the line
     that says what changed cannot be shown, the page opens with that line, word for word, and is
     then a first look. Else run the `git range-diff` command in the worktree, and read the page
     he got (its Markdown version is in its last, closed fold). Put each change of the task's own
     commits under its reason, one short section each, with the commit that made it: a review
     finding, a gap the merge agent found, a repair of a failed check, a repair of a conflict. The
     commits' subjects and the round's review give the reasons. Then, apart, what the base brought
     in: `git log --oneline OLD_BASE..NEW_BASE`, the two bases of the command, told in one line
     ("From the base: 3 commits of other tasks"). Then a link to the whole diff: GitHub's compare
     view of `NEW_BASE...TIP` in the repository of `origin`. Say nothing of his earlier approval:
     the page is made before `propose`, and only `propose` judges whether it stands.
   - **Each criterion and what proves it**, from the first part of the lines: its test and what
     the check gave, or why it has none.
   - **Each decision taken for the owner**: each line of the lines' second part, copied as it is,
     with who took it. Put each in both drafts, and on the page where a person sees it (a closed
     fold is fine, an element with `hidden` is not): `lem land explainer --made` keeps no page
     whose drafts leave one out (`explainer-decisions`).
   - **What is still open**: first what keeps the pull request from green, the lines' third part;
     then the notes, what `notes.md` leaves open. Tell each finding as what a person would meet
     ("a date before 1970 shows as 0 in the report"), never as the code that does it.
   - **The files**, in one closed fold at the end: each file the change touches, with one line on
     what changed in it. Read the diff from the base to the tip for this part and for the
     findings.
2. Write the page and its Markdown version to those paths and nowhere else: with the picture of
   step 3, these are the writes of this job, and the only ones outside the worktree. Run no
   `plannotator annotate`: the page goes to the owner with the pull request and his question, not
   as a review of its own. Commit nothing, change no other file, and leave the worktree as it was.
3. When the brief names a picture, take one PNG of the page with `take-screenshot` at a desktop
   size, from the page's file, to that path, with the browser that the row `browser` of `lem
   doctor` names, `--use-mock-keychain` and a throwaway `--user-data-dir`. The picture is public in
   a public repository: it shows no secret and no absolute path.
4. When the skill is not there, the diff or the `git range-diff` does not read, or the page or its
   picture cannot be made, write nothing and say why in one sentence. A brief whose line
   `refused:` gives a refusal of your drafts names each decision a draft left out: put it in.

Your reply: the paths written, or the sentence that says why there are none; the output of
`git status --short` in the worktree, which is empty.
