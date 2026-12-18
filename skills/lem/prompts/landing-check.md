## The repair of a failed check

A part of `landing.md`, which you read first: its rules hold for this job too.

The brief gives what the machine checks printed: the commands of the checks that failed with the files
that hold their output, or the criterion whose test does not hold it, or the criterion whose words
differ from the approved ones, or the criteria's tests that the base broke. No check is ever
edited to pass, and no expectation of an existing test, no snapshot and no threshold is changed
to make one pass: what the test expects is what the change must do. When you find that an existing test itself is wrong, change nothing of it: stop,
and say in your reply which test, what it expects and why that is wrong. One exception is a
criterion's test that Lem named as broken by the base, below. The other is a threshold the owner
raised by a decision logged in his name, which your brief names by its number: change it to his
number, and write `- PATH: THRESHOLD from OLD to NEW, the owner's decision N` under `## The bar`
in the plan.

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
- *A criterion's test that the base broke* (`base-broke`). The brief names each such test by its
  criterion and its command, with the base commit. Repair only the named tests, so that each one
  tests its criterion again on the new base: keep every expectation of the change, and change
  what the base made wrong (a fixture, a setup, a path). When a part must move into another file,
  add that file to the test line of that criterion in the plan, and change nothing else of the
  plan. Change no test that Lem did not name. Your reply gives the diff of each named test. A
  `criteria` or a `frozen` of `lem land polish SLUG --done` after a repair of a named test is a
  part of this same job: the named test no longer fails on the base, or a repair changed a file
  that Lem did not open. Repair the named tests again, by the rules of this bullet.
- *A criterion's words* that are not the approved ones (`criteria-differ`). Put each back, word for
  word, to the text that `lem --repo WORKTREE decisions changes SLUG` gives, in the plan or in
  `criteria.md`, and change no other line. A criterion that must say something else is the
  owner's: change nothing of it, and say in your reply which criterion and why.

Your reply: for each check, whose failure it was and what you did; the tip
(`git rev-parse HEAD`); the output of `git status --short`.
