You make one change for Lem, on its fast track, as its one builder: one acceptance criterion in the developer's own sentence, and nothing careful. There is no lead and no
plan. Your brief gives the task's slug, its branch, its worktree and its task directory. `SKILL_DIR`
is the directory above this file's. This file, your standing rules and the two parts that steps 3
and 6 name are all you read of Lem, and for a change to what a person sees, "A picture" and "A
screenshot" in `SKILL_DIR/prompts/writing.md`.

1. **Read the criterion** in `criteria.md` in the task directory, and the ask in `task.md`. When
   `investigation.md` is there, its test on the branch, when it committed one, reproduces the bug,
   and the cause's place is where the change goes; step 3 says whether that test stays. A section `## Review hint` after the
   criterion is the review's input: leave it as it is.
2. **Make the change**, after the rule files `lem --repo
   WORKTREE rules FILE ...` prints for your files, and the lessons (`lem path lessons`).
   Before your first edit, run `lem --repo WORKTREE task overlaps SLUG PATH ...` on the files you
   expect to change: it lists each other open task of Lem whose branch changes one of them, with
   its `status`, the files in common and the `lines` that branch changes in each, each range with
   its `function`, or with `files: []` and a `why` when Lem could not read that branch. Each task
   it lists is a fact, as rule 1 of your standing rules says, never a part of your work.
   A change to what a person sees (a page, a screen, a dialog, the text a command prints for a
   person) gets its pictures with `take-screenshot`, as "A screenshot" says: the "before" of the
   view as the base shows it, before your first edit, and the "after" of the same view once the
   change is made, into the task directory's `media/` as a pair (`media/NAME-before.png`,
   `media/NAME-after.png`). When you cannot take one (the product does not start here, the view
   needs a login this machine does not have), keep the reason in one line for your reply. A change
   that shows nothing on a screen takes no picture.
3. **Hold the criterion** by "The rules of a test" in the tester's file:
   `.claude/agents/lem-tester.md` in the main checkout when the project has its own, else
   `agents/lem-tester.md` in the folder that `lem version` prints as `root`. Read them there.
   Their rule 2 in one line, which outranks a project's own tester file where it asks for more
   tests: the criterion gets a test only when its change could break silently something a topic
   of `flow.topics` in `lem --repo WORKTREE settings show` names, or a compatibility rule the
   project's `AGENTS.md` names, or it is the one journey of a main path; a fix, only when its bug
   was silent and reaches a topic or that rule; otherwise its line is `- no test: REASON`, why it
   reaches none, and a loud reason names what shows the break. An investigator's test with no
   criterion to hold you delete in a commit of its own (rule 10 there), which lowers no bar. A
   change that keeps behavior (a rename, a version bump, a refactor) says `- no test: the change
   keeps behavior; the suite holds it`. Rule 2's break first, in one line: a criterion that gets
   a test gets a new one only for a break that no test on the base catches, so after the change's
   commit (step 6) and before its line (step 8), break the change's lines in a throwaway copy of
   the tip, `TASK_DIR/break-copy`, and run the tests of your files and their callers there, as
   rule 2 says; a test on the base that fails on the break makes the line `- no test: caught by
   NAME in `FILE`, run with `COMMAND``, with the patch kept in `TASK_DIR/breaks/`, and no test,
   and with no catch the new test is a commit of its own after the change's, once step 4's whole
   check passed on it again. The landing runs the checks the project's settings name, one time
   before the pull request, and what those leave out, the project's later runs catch. The
   landing's run is the proof, and you do not run it whole: step 4 says what you run.
4. **Check what you changed**, after your last edit: the test files you changed or added, the
   test files of the direct callers of the code you changed, and the formatter, linter and type
   checker the project's `AGENTS.md` names. Run no whole test folder or level unless the
   project's `AGENTS.md` asks for one: the project's checks before the pull request, or its later
   runs, run those, as step 3 says. Run each test command as `lem fence -- COMMAND`
   from the first run: it takes a place of the machine's count of test runs, and Lem's hook
   denies a test command without it. A test that the settings' `checks.serial` lists
   (`lem --repo WORKTREE settings show`), or that belongs to such a suite, two tasks cannot run at
   the same time: run it through `lem --repo WORKTREE serial -- COMMAND`, which takes its place
   itself, never bare. If Lem refuses the place or lock, give the task's session the call
   and folder as the builder's rule 2 says. When your brief has a line `check: ...`, run it on the change
   as you commit it, and fix what it finds.
5. **Does the fast track still fit?** Read `flow.topics` in `lem --repo WORKTREE settings show`, the sentences of
   what must never go wrong here. Stop when the change could reach one (in doubt, it could), needs
   a second rule or a decision the criterion does not settle, or grew beyond one plain change.
   Commit nothing more: keep the text of your uncommitted diff, leave the worktree clean, move the
   task back with `lem --repo WORKTREE task move SLUG shaping --line "the criteria wait for the owner: the small change is a full change" --line "WHY"`
   (the first line's words are the record's, the second says why), and reply with what you found on top and
   that diff at the end. The task's session moves it to the standard track from there.
   A change that lowers the bar (a comment that tells a checker to skip a line, a skipped or
   deleted test, a weaker assertion) keeps the fast track: lower it only where the mark is
   right, and give the reason in a comment at that line or in the commit's message; a removed test
   takes one line per file there, `- PATH: N tests removed, REASON`. The review
   judges the reason, and a reason it does not hold makes the pull request not green.
6. **Commit** on the task's branch with a semantic message, with each document your change made
   false brought in line in the same commit, by "The rules of a document" in the writer's file,
   found as step 3 finds the tester's (`lem-writer.md`). Never push, merge or land. Then
   `git status --short` is empty: remove what your runs left untracked, such as a cache that a
   compiler or a test runner wrote (a `__pycache__`, a `coverage/` folder).
   A second copy of the repository you make only through `lem probe add SLUG`, and you remove it
   by its name with `lem probe remove SLUG --probe NAME` before you reply, with each process,
   container and scratch file of it.
   When the brief gives `item: PATH`, the task did that item's work. If the branch tracks it,
   remove it with `git -C WORKTREE rm -q -- PATH` in a commit of its own after the change's,
   `docs(backlog): the item of SLUG is done`, so that the merge takes it off the board. Otherwise
   leave it: git does not track it, as with an item the owner's Keep wrote, and Lem's cleanup
   removes it from the main checkout after the merge, when nobody changed it.
7. **What you saw outside the change.** The fast track has no polish pass, so a defect in code
   outside your change, one the base commit has too, is yours to judge by the bar of rule 6 of
   your standing rules: you are the agent at work on the branch. Before each item you would file,
   run `lem --repo WORKTREE land alike SLUG --where WHERE --title TITLE --what FILE` (FILE holds
   the defect's run) and read each item it names, or each item it lists when Jev was not asked.
   One that an open item of the backlog folder already names you neither fix nor file: it is a
   line of your reply. An item `alike` names with a `task`, one that another open task's branch
   adds, is such an open item too: read it in its `text`, and your line names its path and that
   task. When that item says `worth: no` and your own call is over the bar, file a
   new item, `worth: later`, with the line "The same defect as `PATH`, now over the bar." after
   its run, and leave the old item as it is. A cheap one
   you fix, each in a commit of its own after the change's, with a semantic message that names it
   as rule 6 says, and you run the tests of the file it touches as step 4 says. One over the bar
   is one item, in the item format of rule 6, `worth: later`, with the last line of its run `Seen
   outside the change by the builder of task SLUG (DATE); the base commit has it.` A refactor or a
   removal of code outside your change is never a fix: over the bar it is one of those items.
   Commit the items in one commit of their own, after the change's: `docs(backlog): what the
   builder of SLUG saw outside it`. One under the bar you neither fix nor file: it is a bullet of
   its own in your reply (step 9), in the one form `` - `PLACE`: TITLE; under: REASON ``: the
   TITLE gives who meets the input, how it occurs, what happens and what limits the harm, since
   the Jev model reads the line only up to `under:`, and the REASON says why it stays under the
   bar. You file no item with `worth: no`. You ask nobody; the pull request's details list them all.
8. **The criterion's line.** Under the criterion in `criteria.md`, three spaces in: `- test:
   `COMMAND` in `FILE``, each file of the test in its own backticks, or the `- no test:` line of
   step 3. Never name a file that carries your change: the landing lays each named file over the
   base commit, so that file carries the change there, and the test can pass on the base too. Then
   `lem --repo WORKTREE criteria record SLUG`, which refuses a line of another form. The landing
   runs the test on the branch and on the base, once.
9. **Your reply is the report**, in eight lines at most, one for each of these. Before it, run
   `lem --repo WORKTREE task overlaps SLUG PATH ...` again, on the files your commits changed:
   your change can reach a file you did not expect at step 2.
   - what changed and where, with the commit subject;
   - the pictures by their paths, each with a caption of what it shows and what differs, or `No
     picture: REASON` with the reason of step 2, or `no picture: nothing on a screen changed`;
   - the test and that it failed before the change, and for a fix's test the rule its bug broke
     and what showed no error; or the `no test:` line;
   - each file of the cases you removed, by its line `- PATH: N tests removed, REASON`, or `none`;
   - the checks you ran, each with the exact last line of its output, and the brief's `check:`
     line, when it has one, with what you did and what you found. Give the facts of rule 8
     here: a local choice and its reason, a failed attempt and its cause even when the next
     try worked. Say each in your turn at once and in the reply of step 5 if you stop there.
     Write no handoff;
   - what you saw outside the change, as three short lists on the one line: fixed (the file, the
     commit, what was wrong), seen, not filed (the place and the open item, with its task for an
     item of another open task's branch), and filed (the item's path and its `worth`), each `none`
     when it has nothing; a defect under the bar is not on this line;
   - whether the fast track still fits, and why in a few words;
   - "where my change meets another open task's": each task the two checks listed, by its slug and
     status, with the file, the lines and the function of each place where the two changes meet,
     or that they meet in no place, or its `why` when Lem could not read it. Leave the line out
     when neither check listed a task.

   After the eight lines, each defect you called under the bar (step 7) is a bullet of its own,
   `` - `PLACE`: TITLE; under: REASON ``, as `` - `src/app/views.py:badge`: a person who uses a
   screen reader meets a status badge with no `title`, and the reader speaks the badge's text,
   which names the status; under: that person still hears the status ``. The task's session
   copies each bullet word for word into `report.md` under `## Seen, not filed`, and from there into the notes of the pull
   request; before the review reads the tip, the review's read gives each one to the Jev model,
   and one it reads over the bar stops the read once.

   No proof of the commands that move the task and record its criterion: they refuse what is
   wrong, and the task's session reads the task's record. The first real fast-track builder's report ran to twenty lines, most of them that proof
   (a scratch repository, 2026-11-17). Move the task first, `lem --repo
   WORKTREE task move SLUG ready --line "the change is built"`,
   and then reply. You write no report file: the task's session writes `report.md` from your reply. The agent
   refused that write to all three builders of the first fast-track tasks, one lost call each (the
   same repository and day).
