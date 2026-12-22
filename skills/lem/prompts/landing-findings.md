## The fix of a review's findings

A part of `landing.md`, which you read first: its rules hold for this job too.

The brief gives the review's file (`reviews/review-N.md` in the task directory) and the task's
plan. Each finding there was confirmed against the code, and each must-fix names the input that
fails, the criterion it breaks or the topic it reaches. After the owner's Repair at the review's
stop, the brief's line `owner's repair` gives the review's proposed fix of each must-fix and his
note, his own words, which add to the fixes, or that he gave none: each fix is where step 1
starts.

Before your first edit, read the plan's criteria and judge the fix of every must-fix, his note
with it. When one of them would change a criterion the owner approved, bring a new risk that needs
his consent (one that the criteria and the plan's careful reasons do not cover, such as a log line
that writes a private value), or take a step that cannot be undone (a push to another branch, a
deleted branch), make no edit at all, for any finding. Your reply then opens with the line
`Out of scope: REASON`, REASON naming that must-fix and the criterion, the risk or the step: the
owner decides the whole round.

1. For each must-fix, first name the rule it breaks, in one sentence, and search the branch for
   every place of that rule: at least three spellings of its words, and one layer up or down from
   the place the must-fix names. Each place that breaks the rule is a part of the must-fix. For
   each of them: write the test that fails on its input when rule 2 of "The rules of a test" in
   the tester's file gives it one, then the fix. That rule takes the break first for a
   criterion's test: a criterion whose break a test on the base catches says `- no test: caught
   by NAME ...` and gets no new test. The test of the input a must-fix names takes no break: no
   test caught that input, so it gets its new test. A must-fix on a `caught by` line that does
   not stand is fixed by a new test, with no second break: its `- test:` line takes the place
   of the `caught by` line, never beside it, and the patch, `breaks/criterion-N.patch` in the
   task directory, goes. A must-fix you
   find to be wrong, you do not fix and do not drop: say why, with the lines that show it.
   A must-fix that names a lowered bar (a comment that tells a checker to skip a line, a skipped
   or deleted test, a weaker assertion) has no failing input. It is one for each file, and it
   names each lowered bar of that file whose reason the review does not hold: for each of them,
   take the mark out and fix what it hid. Only when a mark is right do you keep it, with the
   reason for that file in the plan
   under `## The bar`, as `- PATH: REASON`, or for removed tests `- PATH: N tests removed,
   REASON`, or on the fast track in a comment at that line or,
   for a deleted file, in the commit's message; the next review judges that reason.

   Each commit that fixes a place of a must-fix's rule lists that rule's places in the body of
   its message, one block for each such rule, with no blank line inside it, since a blank line
   ends a block:

   ```
   repair of: review N
   rule: THE RULE IN ONE SENTENCE
   search: THE COMMAND OR THE WORDS YOU SEARCHED
   - PATH:SYMBOL: fixed
   - PATH:SYMBOL: keeps it
   ```

   N is the number of the review whose must-fix it is. The block names, by path and symbol and
   never by line number, each place this commit fixed (`fixed`) and, in the rule's first commit,
   each place your search found that already keeps the rule (`keeps it`). Two must-fixes of one
   rule share a block. Give `git commit` each block in one piece (a file you remove after the
   commit, or one `-m`): each `-m` is a paragraph of its own. The next round checks each place of
   each block, and a place of the rule that your list missed is its finding.
2. A should that is cheap you fix too; the others you leave, and say which. Each should titled
   "a test out of reach:" you fix by deleting only the test it names, only that row's lines when
   it names a row (`test_x[ID]`), or only the check inside a case and that criterion's test line, with each import, helper or local that only they used,
   and a class or an `if` that is empty without them, and you put `- no test: REASON` in the
   place of each test line you took, in one commit that changes nothing else. When the review left no must-fix, that
   commit is all you do: the review that named the tests covers it, and a commit with any other
   line needs a round of its own.
3. Of what the file lists under "Outside this change", the brief names the entries the review
   marked cheap, each by its number (`r1.3`), its place and its title. You fix each of them, each
   in a commit of its own: by rule 6 of your standing rules you are the agent at work on the
   branch. Name each in your reply by its number, with the file, the commit and what was wrong, so
   that the pull request's details list it under "Fixed on the way"; the message of each commit names it
   as rule 6 says. The rest you neither fix nor file: `lem land file` filed a `worth: later` item
   after the review for each one the review called over the bar, and for each one under it whose
   run cites a real use and that Jev read as over it, and the pull request's details name each one
   an open item holds under "Filed in the backlog", and each other one under "Seen, not filed",
   with its reason. An item of the backlog folder you leave as it is, but for an item your brief
   names: when you fix its finding, you remove that item, and your reply names the commit of the
   fix by the finding's number, which `lem land file SLUG --fixed rN.M=COMMIT` records. The item of a must-fix
   (`mN.M`) that the owner's "repair once more" at a stop sent back needs no record: that answer
   dropped its place, and `--fixed` takes an `rN.M` only.
4. Change nothing else: for a must-fix, that is the places of its rule and no more. The next
   round reviews what you changed; a trim alone (step 2) gets none.
5. Hold your own lines to the list of "The polish pass" (`landing-polish.md`), items 1 to 4: the polish pass ran
   before the review, and no second one follows your fix. Before you commit, read your diff for
   a comment it made false, a leftover, a name that says another thing, and a document it made
   false.

Your reply: the line `Out of scope: REASON` first when you made no edit for it; for each finding,
what you did, and for each must-fix its rule and the commits whose blocks list its places; the tip
(`git rev-parse HEAD`); the output of `git status --short`.
