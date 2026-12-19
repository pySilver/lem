# A review counts only for the test output that it read

careful: yes, because a defect here reaches two topics of the owner's: "A pull request says green when it should not" and "A criterion's test is taken as its proof when it is not"; tasks 1 and 2 decide whether an old review still counts for a criterion.

## Acceptance criteria

Size: full, because the record of the criteria's run, the binding of a review to it and the due rule of the short read all change.

1. When a later run of a criterion's test prints something other than what the review read, for example `OK (skipped=1)` after a rebase where it used to print `OK`, the old review no longer counts for that criterion, and the pull request is not green until an agent has read the new output.
   1. Task T has criterion 2 with the test `test_refund_total`.
   2. On the branch the test prints `OK`, and the review says that the test fails on the base because the change is missing there.
   3. The base moves, and Lem rebases the branch with no conflict and runs the checks again.
   4. On the new tip the test prints `OK (skipped=1)`.
   5. The old review does not count for criterion 2, and the pull request is not green until an agent has read the new output.
2. When a test's output changed and the review leaves nothing else open, one agent reads only what the tests printed on the branch and on the base, not the code; when another review is due, that review reads the new output too. When the agent says that the new output still proves the criterion, the criterion counts again, with no review round and no question to the owner, and the pull request lists that read. When it says that it does not, the pull request is not green, and the reason names the criterion and the agent's why, for example "criterion 2: no proof, the test was skipped on the branch".
3. When a test's output differs from the output the review read only in the time the test took or the path of the run's temporary folder, for example `1 passed in 0.12s` and then `1 passed in 0.31s` after a clean rebase, the old review still counts and no new read runs; any other difference, such as `2 passed` in place of `1 passed`, a timestamp, a random seed or a port number, makes an agent read the new output before that criterion counts again.
4. When you update Lem while a task waits to land, each review that counted for a criterion before the update still counts after it, and when you go back to the release before, each review counts there as that release judges it.
   1. Under Lem 0.4.35, the review of task T counts for criterion 2, and the pull request is green.
   2. You update Lem to the next release, and the pull request stays green.
   3. Lem rebases task T and runs the checks again. The review from before the update kept no record of the output it read, so the new output gets the one read of criterion 2.
   4. You go back to Lem 0.4.35. It still reads task T, and each review that the newer release recorded counts there as it would have counted under 0.4.35.

## How it works

The criteria's tests run again after a clean rebase, and this decides whether the old review still counts for each criterion.

```mermaid
flowchart TD
  A["The checks run the criteria's tests again"] --> B{"Is each output the one the newest review read?"}
  B -->|"yes, or only times and temporary folders differ"| C["The old review counts for the criterion"]
  B -->|"no"| D["One read of the new output is due"]
  D --> E{"Does the reader say the output proves the criterion?"}
  E -->|"yes"| F["The criterion counts again"]
  E -->|"no"| G["Not green, with the reader's reason"]
  D -->|"two silent attempts"| H["Not reviewed: not green"]
```

## Today

`green_proof.evidence` (`src/lem/model/landing/green_proof.py`) binds a verdict to the criterion,
the command, the files, the exit on the base and whether a branch output was kept, never to what
the output says. A verdict is cut off only after a failed run on a covered tip
(`green_proof.fenced`), and only then is the short read due (`review.later_run`). A clean rebase
carries the review (`carry`, `review_cover.covers`), the checks run again, and a pass that now
skips keeps the same evidence key: the old verdict counts. Astra reproduced this on a copy of PR
309's carry (`.claude/reviews/2026-12-12/astra-deep-review/evidence/skip_copy.py` in the main
checkout); in 14 of 197 final records a carried review met new output (`carried_output.py` of the
same folder).

## How it holds

- **What the reviewer read.** The run of the criteria's tests (`app/landing/checks_red_run.py`,
  `Run.tried`) keeps the end of what each test printed on the branch (`checks_red_words.End`). It
  records on each test a digest of that end, with times and the run's temporary folders masked, in
  a new key of `RedTest` beside the old ones. The mask is a pure function of the model layer,
  given the bytes and the folders the run used (`Run.side`'s two places, and the system's
  temporary folder).
- **The verdict is bound to it.** `green_proof.evidence` takes that digest into the tuple it
  hashes when the test has one, and leaves the tuple as it is when it has none (a run of the
  release before). The brief gives the reviewer that evidence (`app/landing/review_proof.py`
  calls `green_proof.evidence`), and the reviewer gives it back, so a verdict is bound to the
  output its brief showed. A run between the brief and the answer changes the evidence, and
  `green_proof.refused` refuses the answer, as it refuses unknown evidence today.
- **The release before keeps its key.** `review.decide` writes each verdict with today's key in
  `Proved.evidence` (the formula with no digest, which the release before computes) and the key
  that binds the output in a new key of `Proved` beside it; it finds the test of each answer by
  the key the brief gave. The new release matches a test that has a digest only by the new key,
  so a verdict from before the update (no new key) does not count for a run with a digest, and a
  test with no digest by `evidence`, as today. The release before reads past the new key and
  matches by `evidence`, so its verdicts count there as it judges them.
- **Changed output gets the short read.** `review.later_run` is also due when the run on record
  is on this tip, the newest answered review gave verdicts, that review leaves the change nothing
  else (`unmet`), and a test of the run has evidence that none of its verdicts binds. The read is
  the one that exists: `kept_apart`, `short`, `floor_of` and `decide` take it as they take it after
  a failure, with its own silent limit (`review_cover.later_held`). `fenced` stays as it is.
  `review.renewal` owes the read to an open pull request whose proposal came before that run, by
  the same rule (`phases.py` and `begin_cause.py` call it).
- **No round is lost.** The short read is `of="resolution"`, so it counts no round
  (`review_due.rounds`). A changed output on a tip whose review leaves something else open gets no
  short read: the round that is due reads the run on record, as today.
- **The short read already judges new evidence.** `skills/lem/prompts/review.md` tells the reader
  that a test whose evidence no earlier review judged is judged on both sides. Its sentences that
  say the read follows a failed run alone change, and so does its match of a verdict of `reads`
  with the brief's `evidence`: an entry of `reads` keeps today's key in `evidence`, so the match
  takes the new key where the entry has one, or the reader judges both sides of every test.

## Rules and their places

- **A verdict on a criterion's test binds the masked digest of the branch output it read, when
  the run kept one.** Searched as `evidence(`, `Proved(` and `branch_output`, and one layer up
  (the callers of `green_proof.evidence`): `green_proof.evidence`, `green_proof.reasons`,
  `green_proof.refused` and `review_proof.told`. Only `green_proof.evidence` computes the key, so
  task 2 owns the one place, and the others follow it.

## Decisions

- **A changed output is a changed masked digest, not any new run.** The other way, a short read
  after every clean rebase whose checks ran again, needs no mask but starts a reader in each of
  the 14 tasks of the measure above, also when nothing changed. The ask names "changed output".
  The mask errs on the safe side: an output that changes in a way the mask does not know (a random
  seed, a port, a timestamp) starts one short read, and nothing makes an output that changed look
  the same unless the change is only a time or the run's temporary folder.
- **Only the branch output is bound, not the base output.** The base's exit is in the evidence
  already, so a base that now passes cuts the verdict off today. A base output holds tracebacks
  whose line numbers move with each move of the base, so binding it would start a short read
  after most clean rebases. The ask's case and Astra's probe are both on the branch side.
- **A verdict of the release before keeps today's rule.** A test with no digest keeps today's
  evidence key, so a task in its landing during an update keeps its verdicts until a run of the
  new release.
- **The old key keeps its meaning; the output's key goes beside it** (decision 3, the dialectic).
  Writing the new formula into `Proved.evidence` would leave a task that goes back to the release
  before not green with no review due there (`review.later_run` needs a failed run, and the old
  review still covers the tip), and the rule of `AGENTS.md` says a new key goes beside the old
  one. With both keys, the release before judges the task as it does today, the defect too.
- **Not the owner's approval, not the code review.** Both carry over a clean rebase as today (the
  owner's ruling "The approval stands through a moved base and a conflict"). Only the verdict on
  the test output changes.
- **The pull request lists the short read as it does today.** `app/landing/pr_reviews.py` gives
  each short read its own line, and `app/landing/pr_criteria.py` shows the verdict under each
  test, so a criterion that an agent alone cleared shows there with no new code.

## Tasks

1. **The digest of what the reviewer reads.** At the run of the criteria's tests, record on each
   test the digest of the end of its branch output, with times and the run's temporary folders
   masked, in a new key of `RedTest` beside the old ones. Serves criteria 3 and 4. Files:
   `src/lem/records/red.py`, `src/lem/app/landing/checks_red_run.py`, a model module for the mask
   under `src/lem/model/landing/`. Tests first: the mask is a pure function whose cases (pytest's
   `1 passed in 0.12s` and `1 passed in 0.31s`, unittest's `Ran 1 test in 0.002s` and `Ran 1 test
   in 0.004s`, `OK` and `OK (skipped=1)`, two temporary folders, `1 passed` and `2 passed`, two
   timestamps) a red test states before its code.
2. **The verdict bound to the output, and the short read of changed output.**
   `green_proof.evidence` takes the digest when the test has one; `review.decide` writes today's
   key in `Proved.evidence` and the output's key in a new key of `Proved` beside it;
   `green_proof.verdicts` and `reason` match by the new key for a test with a digest and by
   `evidence` otherwise; `review.later_run` is due on a run whose evidence the newest answered
   review's verdicts do not bind, and `review.renewal` owes it to an open pull request, as "How it
   holds" says; `review.LATER_RUN` and the docstrings of `green_proof`, `review` and
   `RedTest`/`Proved` say both causes. Serves criteria 1, 2 and 4. Files:
   `src/lem/model/landing/green_proof.py`, `src/lem/model/landing/review.py`,
   `src/lem/records/red.py`, and `src/lem/app/landing/review_proof.py` only if the brief needs it.
   The case that proves it: Astra's skip on a copy of a clean carry, a review with a verdict on
   `OK`, then a run that prints `OK (skipped=1)`: the proof gives a reason and the short read is
   due; an answer of the short read that says it shows clears it; a record of the release before
   (a test with no digest) keeps its verdict; a verdict the new code writes keeps in `evidence`
   the key that `green_proof.evidence` of the tag `v0.4.35` gives for its test. Tests after: where
   the cases sit depends on the shape of the due rule in `later_run`.
3. **The texts of the short read.** The stage and prompt texts say that the short read follows a
   failed run only: `skills/lem/stages/land.md` (the paragraph on a brief whose `later_run` is not
   null) and `skills/lem/prompts/review.md` (the paragraph "When `later_run` in the brief is not
   null"). Each says the two causes: a failed run and a later pass, or a later run whose output
   differs from the one the newest review read. In `review.md` the match of an entry of `reads`
   with the brief's `evidence` names the new key of `Proved` where the entry has one. The writer
   takes it.

## What it will not verify

- A move back to the release before shows a pull request as that release judges it: a test that
  the newer release found skipped can show green again there, as it does today. The fix holds
  from this release on, and the two-release rule keeps the old key's meaning for the old reader.

- How often a real output changes by a random seed or a timestamp that the mask does not know:
  no record keeps the outputs of past runs, and each such case costs one short read, not a false
  green.
- A historical skip in a real merge: Astra's probe shows the rule, not a past false green.
