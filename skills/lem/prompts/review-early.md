# The early read, and the review that takes its answer

A part of `review.md`, read when its brief asks for an early read, or gives you the answer of
one (`early` is not null). The rules of `review.md` hold here, but for what this file changes.

## An early read

A brief that `lem land early` published, `early/RUN/read-DIGEST.json` in the task directory with
the keys `run`, `folder` and `answer` and no `record`, asks for an early read, on the fast track:
you read the change while the run `run` of the checks runs on `tip` and `base`, and the review
after that run passes takes your answer. Your inputs hold no `proof` and no `overlaid`, since no
test of the run has printed yet. Take steps 1 to 6, and every part of step 7 but the proof (its
third and fourth paragraphs): the bar, each `- no test: REASON` line against `topics` and the
compatibility rule, the replay of each `caught by` line, and the level, the repeat and the reach
of each test the diff adds. `attempt` and `reads` are those of the review that is due after a
pass.
- Work only in `folder`, the run's own folder. First clone the worktree there at the tip:
  `git clone --quiet WORKTREE FOLDER/copy`, then `git -C FOLDER/copy checkout --quiet --detach
  TIP`. Read the diff of `range` in the clone, run the review tool's round with the clone in the
  place of the worktree and `folder` in the place of `reviews/` (step 4), and replay each `caught
  by` line in the clone (step 7).
- Read and run nothing in the worktree, where the checks run and, after a red run, a repair
  builder works. The brief's `rules` command is the one exception: it only reads git there.
- When the run ends red, refused or stopped, nobody waits for you and nobody stops you: run to
  your end in your folder. Your answer then counts for nothing, and the next run's early read has
  a folder of its own.
- Select reports for a check by step 5, those of step 7 too, and start no check:
  `review-check.md` is the review's after a pass, which asks one agent for the cases of the
  round. Your file gives them under the heading `## Selected for a check`, with `none` under it
  when you select none: each case with its reports, its reasons, its places, its input or steps,
  the behavior expected, and your call, marked provisional, which your answer counts as it is.
- In the place of step 8's two files, write two in `folder`: `review.md`, whose first line names
  `run`, `tip` and `range`, then what step 8 asks of `review-N.md`; and your answer at `answer`
  (`review.json`), the record of step 8 with `attempt` and `tip` as the brief has them, `proof`
  `[]`, and one key more, `early`, the brief's `run`. That key marks it: `lem land read --record`
  refuses it (`early-answer`), so the review after the checks writes the record.
- Remove the clone before you reply (`rm -rf FOLDER/copy`). Your reply is the two paths, the
  run's id, and the line of the last paragraph of `review.md`.

## A brief whose `early` is not null

On the fast track, an early read of the change ran while the checks of `early.run` ran, and Lem
gives it to you only for the run that passed on `tip`, for your `attempt`, at your `floor` or
above. Its answer is `early.answer`, and its file `review.md` is beside it. Read both. When the
answer's `early`, `tip` or `attempt` is not `early.run` and your brief's `tip` and `attempt`, or
the first line of its file names another `range` than your inputs, take nothing of it: read the
whole change by steps 1 to 8 of `review.md`, as with `early` null. Else take none of steps 1 to 6
and none of step 7 but the proof:
- Take as they are the early read's careful call, its `kind`, what it ran and left out, who
  answered and who was silent, its findings with their labels and bar calls, its `outside`,
  `should_items`, `bar` and `out_of_reach`, and its verdict and replay of each `no test` line;
  but for the call of each case it selected for a check.
- Judge each entry of `proof` by the third and fourth paragraphs of step 7, from `printed`,
  `branch_printed`, the test's command and files, and `overlaid`. Of the diff, read only what a
  verdict needs: a file of `overlaid`, or the unit a failure names. Each "no" is a must-fix that
  step 7 gives, added to the early read's.
- The cases for a check are those under `## Selected for a check` in the early read's file, and
  each that your verdicts on the proof select by step 5. A file with no such heading comes from
  an older Lem: read the reports of its round in its folder, as the harness file names the
  tool's files, and its findings, and select by step 5. With one case or more, follow
  `review-check.md`, also with an empty `proof`, and change only the calls and the counts that
  its cases move.
- Write the two files of step 8: `review-N.md` holds the early read's file under one line that
  names it and its run, then your verdict on each entry of `proof`. With a case, the part
  `## The check` of `review-check.md` takes the place of its `## Selected for a check`, and each
  call the check moved is final wherever that file gives it: a finding with its heading and
  label, each list and each count. A case shown wrong is no finding there, and the line of a
  must-fix of review M that it shows wrong says `rejected`; each line of review M's must-fixes
  that no case moved stays as the early read gave it. No provisional call stays: the repair reads this
  file, never the early read's own. `review-N.json` is the early answer with your `proof`,
  `must_fix` and `must` with each must-fix of the proof added, the calls and counts the check
  moved, and no key `early`. With no proof and no case, the record is the early answer without
  its key `early`.
