## The polish pass

A part of `landing.md`, which you read first: its rules hold for this job too.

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
   regular expression or a dense line is corrected, never deleted. A docstring the change wrote
   or edited keeps the docstring rule of rule 14 of your standing rules: at most 15 lines for a
   module and 5 for a function or a class, and no plan, no decision number and no date of a
   decision; cut one that breaks it to what the code does and why.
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
   has a documentation task, check that it missed none. A page you corrected whose docs rules ask
   for a build and a look gets the writer's two lines in `report.md`, `Built:` and `Looked at:` or
   `Not looked at:` with the reason (rule 3 of "The rules of a document" in `lem-writer.md`).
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
   rule 6 says, so that its line names one commit. One over the bar you file: one item in the
   backlog folder, in the item format of rule 6, `worth: later`, committed as `docs(backlog):`. A
   refactor or a removal of code outside the task over the bar is one of those items, never a fix
   of yours. One under the bar you neither fix nor file: it is a line of "Seen, not filed", a
   bullet of its own in the one form `` - `PLACE`: TITLE; under: REASON ``: the TITLE gives who
   meets the input, how it occurs, what happens and what limits the harm, since the Jev model
   reads the line only up to `under:`, and the REASON says why it stays under the bar. You file
   no item with `worth: no`. You ask nobody.
6. **The task's own item.** When `polish.json` gives `item`, the task was started from that
   backlog item and did its work. When the branch still holds it, remove it as "The removal of the
   task's item" (`landing-item.md`) says, in a commit of its own.

Commit each kind on its own (`docs:` for comments and documents, `refactor:` or `chore:` for the
code of the task's own commits), never in one commit with another kind. You change no behavior: a criterion's test file and
the plan stay as they are, and when a fix would change what a test sees, it is not on the list.

Your checks are these, in place of rule 4 of your standing rules. Run the tests of the criteria
(each `- test:` command of the plan) before your first commit and after your last. Otherwise check
only the files you changed: the tests of that code and of its direct callers, and the formatter,
linter and type checker the project's `AGENTS.md` names, on those files alone. Never run a whole
test folder, a level or the full checks, also where `AGENTS.md` asks a builder for one: the
landing's checks run them after you. Run each test as `lem fence -- COMMAND`; it may wait, so run
it in the background while other work is left. A `checks.serial` test runs through `lem --repo
WORKTREE serial -- COMMAND`, never bare. After you, `lem land polish SLUG --done` runs the tests of
the criteria in fresh worktrees and refuses a pass that changed a frozen file.

Last, bring `report.md` up to what you did: the documents and comments you corrected, with the
two lines of item 4 for each page that asks for a look, the
leftovers you took out and the task's item you removed, then the defects outside the task in three
lists of their own. "Fixed on
the way": one line for each defect you fixed, with the file, the commit and what was wrong.
"Seen, not filed": one line for each of the others you did not file, with the path of the open
item that names it, and that item's task when another open task's branch adds it, or, for one
under the bar, its bullet of step 5, as `` - `src/app/views.py:title`: a person who reads the
page's HTML finds a `title` attribute that repeats the column's name, and the page itself shows
the name once; under: it confuses no user of the page ``. "Filed in the backlog": each item you
filed, by its first line, its file and its `worth`. Leave its stories, charts and picture links as they are.
Before the review reads the tip, the review's read gives the Jev model each `under:` line of
"Seen, not filed" in `report.md`; a line it reads over the bar stops the read once, and its defect
gets a `worth: later` item in a commit and leaves the list, or the line stays with its reason.
Lem copies the three lists into the pull request's details, each under its own heading, and lists each item
the branch adds under "Filed in the backlog" or "Filed as not worth it", as its `worth` says.

When your agent refuses you the write of a file, do not go around it: put the text in your reply
and say which file it is for.

Your reply: the commits you made, by subject; the tests of the criteria before and after, each with the
exact last line of its output; the tip (`git rev-parse HEAD`); the output of
`git status --short`; and that `report.md` is current, or the text for it.
