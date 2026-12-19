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
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/green/test_proof.py` in `tests/unit/landing/green/test_proof.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_later_run_read.py` in `tests/unit/landing/test_later_run_read.py`
2. When a test's output changed and the review leaves nothing else open, one agent reads only what the tests printed on the branch and on the base, not the code; when another review is due, that review reads the new output too. When the agent says that the new output still proves the criterion, the criterion counts again, with no review round and no question to the owner, and the pull request lists that read. When it says that it does not, the pull request is not green, and the reason names the criterion and the agent's why, for example "criterion 2: no proof, the test was skipped on the branch".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/green/test_proof.py` in `tests/unit/landing/green/test_proof.py`
3. When a test's output differs from the output the review read only in the time the test took or the path of the run's temporary folder, for example `1 passed in 0.12s` and then `1 passed in 0.31s` after a clean rebase, the old review still counts and no new read runs; any other difference, such as `2 passed` in place of `1 passed`, a timestamp, a random seed or a port number, makes an agent read the new output before that criterion counts again.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/green/test_printed.py` in `tests/unit/landing/green/test_printed.py`
4. When you update Lem while a task waits to land, each review that counted for a criterion before the update still counts after it, and when you go back to the release before, each review counts there as that release judges it.
   1. Under Lem 0.4.35, the review of task T counts for criterion 2, and the pull request is green.
   2. You update Lem to the next release, and the pull request stays green.
   3. Lem rebases task T and runs the checks again. The review from before the update kept no record of the output it read, so the new output gets the one read of criterion 2.
   4. You go back to Lem 0.4.35. It still reads task T, and each review that the newer release recorded counts there as it would have counted under 0.4.35.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/green/test_proof.py` in `tests/unit/landing/green/test_proof.py`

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
  `Run.tried`) keeps the end of what each test printed on the branch (`checks_red_words.End`,
  the last `TAIL` bytes). Before that cut, while the whole output is still in its file
  (`checks_red_words.printed`), it computes a digest of the whole branch output, masked line by
  line, and records it on the test in a new key of `RedTest` beside the old ones. The digest is
  of the whole output, not of the kept end: a line that changes before the last `TAIL` bytes
  (a summary line followed by more suites) changes it, and a time whose length changes cannot
  move a cut it is taken before (question 3 of the talk). The mask is a pure function of the
  model layer, given one line and the folders the run used, and it replaces only these (the
  narrower mask of decision 9, which the gate took from criterion 3):
  - the time a test took, in the forms that known runners print it: pytest's summary (`1 passed
    in 0.12s`, its counts before `in` with pytest's own outcome words: `passed`, `failed`,
    `skipped`, `deselected`, `xfailed`, `xpassed`, `warning`, `error`, the `subtests` ones, or
    `no tests ran`), with the `=` padding of its whole line, which a longer time narrows, made
    one `=` on each side; unittest's `Ran 1 test in 0.002s`; and Lem's own runner's `in 2 s`
    before `, budget` or `, no budget` (that first number only). Any other number with a unit of
    time stays: `timeout 2 s`, `budget 150 s` and `1 retry in 0.1s` are no time the test took;
  - a temporary folder of the run: the run's two places (`Run.side`), and, under the system's
    temporary folder (`tempfile.gettempdir()`, and `/tmp`, `/private/tmp` and `/var/folders/…/T`
    in each spelling), only a name Lem or pytest is known to make there: `tempfile`'s own `tmp`
    and its eight random characters, `lem-test-` and its eight (`lem-test-ab12cd34`, the folder
    of `tests/__main__.py`), and pytest's `pytest-of-USER/pytest-N`. Any other name there
    stays: `/tmp/seed-41`, `/tmp/seed-1d095fa2` and `/tmp/ran.log` are no folder of those, and
    a name of another tool costs one short read when it changes.
  Nothing else is masked: a count (`1 passed`, `2 passed`), `OK` against `OK (skipped=1)`, a
  timestamp, a seed and a port each change the digest. A runner whose time takes another form
  costs one short read when its time changes.
- **What the reader of changed output reads** (decision 10, which the gate took from criterion
  1). When a test passes on the branch and prints more than `TAIL` bytes there, the run also
  keeps its whole branch output, as `checks_red_words.whole` keeps it today for a test that fails
  there, in a file named by the same digest, written and removed with the kept end. The brief
  gives its path beside `branch_printed` (`review_proof.Proven`, a new key), and the short read of
  changed output reads the whole file when the brief gives one, so a skip printed before the last
  `TAIL` bytes is on its page. A review of the change reads the kept end, as today.
- **The verdict is bound to it.** `green_proof.evidence` takes that digest into the tuple it
  hashes when the test has one, and leaves the tuple as it is when it has none (a run of the
  release before). The brief gives the reviewer that evidence (`app/landing/review_proof.py`
  calls `green_proof.evidence`), and the reviewer gives it back. A run between the brief and the
  answer changes the evidence, and `green_proof.refused` refuses the answer, as it refuses
  unknown evidence today.
- **The file the brief names holds the bytes of its key.** Today a run writes each end under one
  name per test and side (`checks_red_words.tail`) before its record (`checks_criteria.red`:
  `heard.write`, then `tasks.applied`), and `with_red` can still refuse that record (the criteria
  changed while it ran), so the file can hold a newer run's words under the older record
  (question 2 of the talk). The branch end's name takes the first 12 characters of the test's
  digest (`criterion-2.1.branch.DIGEST`), so a run with another output writes another file, and
  the record names the file of its own output. Each branch file is written whole or not at all,
  through `kernel.files.write_whole` in place of `Path.write_bytes` (decision 8, which the gate
  took from the rule of `kernel/files.py`: a reader finds the old file or the new one, never a
  part), so a full disk during a rerun of the same output cannot leave an empty file under the
  record. `kernel.files.publish` does not fit: two runs whose outputs differ only in a time share
  one name with other bytes. After the record is written, `checks_criteria.red` removes each
  branch file of the task's folder that the record does not name, so the files do not gather. A
  run of the release before, with no digest, keeps today's name. The base end keeps its one name:
  the base output is no part of the key.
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
- **An open pull request owes the read by the record, not by a clock.** `review.renewal` keeps
  its rule for the failed run. For changed output it is true while `later_run` is due by that
  cause and `review_cover.later_held` does not hold, with no comparison of times: `Red.at` is the
  start of a run, before its wait for a place (`cli/criteria/red.py`), so a run can end after a
  proposal that never saw it (question 5 of the talk). This needs no guard against a read asked
  round after round: an answered short read binds the new evidence, so `later_run` is no longer
  due, and two silent ones end it by `later_held`. `phases.proposed_again` and
  `begin_cause.cause_of` call `renewal` and follow it with no edit.
- **An open pull request stops saying green while the read is due on its own commits**
  (decision 11, the ladder's pick of question 6 of the talk, unsettled). When a run on the
  proposed tip of an open pull request prints what no verdict binds (`review.changed`; case 2:
  the tests ran again on the same commits), also after two silent reads, Lem writes the line "not green: one read of new test
  output is due" into the pull request's description on GitHub at once, with the forge's edit of
  a description that `propose_push.asked` uses, and the board's panel shows the same line in place
  of the last proposal's green (`board/views/panel/verdict.py`), and no "waits for your merge"
  (`model/owner/merging.py`, `proposed_wait`, which today does not ask `renewal`). The
  `proposed` record is not changed, so the merge agent is not called for the line; the round's
  new proposal writes the description again, green or not green with its reason. A clean rebase
  (case 1) keeps today's path: the round already runs, the board says "Checks and review", and
  GitHub still shows the old commits until the proposal. The failed-run case keeps today's path
  too: it is a defect outside the task (the ruling on defects outside the task), for an item.
- **No round is lost.** The short read is `of="resolution"`, so it counts no round
  (`review_due.rounds`). A changed output on a tip whose review leaves something else open gets no
  short read: the round that is due reads the run on record, as today.
- **A short read keeps the code's cover of the review under it.** Today `review.newest` takes the
  newest answered attempt, a short read too, and `unmet` judges its cover; but a later clean
  rebase carries the newest review of the change (`carry.newest`, `base_kept.marked`), so after
  that rebase the short read covers nothing and the task gets `STALE` and a round, or "two rounds
  reviewed it" (question 4 of the talk, on PR 309's record). So `review_cover.covers` gives a
  short read of a later run (`later_run` not null on the attempt, as `review_changes.py` already
  tells it apart) the cover of the review of the change it stood on: it covers its own tip, and
  each tip that `carry.newest` covers when that review is older than the read. `later_run` needs
  that review to leave nothing open before a short read is due, so the read never widens a
  cover. `unmet` uses `covers`, so `review.rounds`, `later_run` and `green_review.review` follow
  with no edit; `review.newest` and `carry.newest`, each with about ten callers, stay as they
  are. The must-fix and the floor stay as today: the short read's own counts, and the floor of
  the round before it (`review_cover.too_small`).
- **The short read already judges new evidence.** `skills/lem/prompts/review.md` tells the reader
  that a test whose evidence no earlier review judged is judged on both sides. Its sentences that
  say the read follows a failed run alone change, and so does its match of a verdict of `reads`
  with the brief's `evidence`: an entry of `reads` keeps today's key in `evidence`, so the match
  takes the new key where the entry has one, or the reader judges both sides of every test.
  `skills/lem/prompts/feature-review.md` replaces step 1 of `review.md` for a feature, and
  `review_brief.made` can give a feature's brief a `later_run` (question 7 of the talk): its step 1
  says that a brief whose `later_run` is not null is the short read of `review.md`, and that
  its own steps 1 to 3 do not apply to it.

## Rules and their places

Searched again in the talk (question 10) as `evidence(`, `.evidence`, `Proved(`, `branch_output`,
`later_run`, `renewal` and `newest(`, and one layer up (the callers of each).

- **The mask: which differences of an output count.** Task 1 owns it. Its one place is the mask
  module under `src/lem/model/landing/`; `checks_red_run.Run.tried` applies it to the whole
  branch output and records the digest in the new key of `RedTest` (`records/red.py`). Task 2
  never masks: it reads the recorded digest.
- **The branch files hold the bytes of the record's digest, whole or not at all.** Task 1 owns
  it: `checks_red_words.tail` names the kept end, and the whole output of a long passing test, by
  the digest; `End.write` writes through `kernel.files.write_whole` (decision 8); `Side.named` puts
  the names on the test; and `checks_criteria.red` removes the branch files the record does not
  name after the record is written. `checks_red_words`' module docstring ("the words are no part
  of the evidence") changes with it.
- **The short read of changed output reads the whole output when Lem kept it** (decision 10).
  Task 2 owns the brief's side: `review_proof.Proven` gives the whole file's path beside
  `branch_printed`. Task 3 owns the text: the paragraph of `prompts/review.md` on a brief whose
  `later_run` is not null.
- **A verdict binds the digest of the branch output; today's key stays beside it.** Task 2 owns
  it. `green_proof.evidence` computes the new key (with the digest when the test has one), and a
  function beside it, today's formula, gives the key the release before reads. Places that write:
  `review.decide` (both keys into `Proved`, the new one in a new key of `Proved`,
  `records/red.py`). Places that match: `green_proof.verdicts` keys each verdict by its new key
  where it has one, else by `evidence`, so that `green_proof.reason`, `green_proof.reasons`,
  `green_proof.refused`, `review_proof.told` and `proven` (one entry for each key), and
  `pr_criteria.judged` and `verdict_lines` follow with no edit, since each looks up
  `green_proof.evidence(test)` in that map or in a map of its own built the same way. Text: the
  match of `reads` in `prompts/review.md` (task 3).
- **When the short read is due: a failed run and a later pass, or a later run whose output no
  verdict of the newest answered review binds.** Task 2 owns it. Its place is `review.later_run`,
  and `review.renewal` for an open pull request; `kept_apart`, `short`, `floor_of`, `decide`,
  `review_brief.made` (through `short`), `phases.proposed_again` and `begin_cause.cause_of`
  (through `renewal`) follow it with no edit. `review.LATER_RUN` says both causes. Texts: the
  paragraph of `stages/land.md` on a brief whose `later_run` is not null, `prompts/review.md` and
  `prompts/feature-review.md` (task 3).
- **While the read of changed output is due on an open pull request's own commits, nothing
  shows it green** (decision 11). Task 4 owns it. Its places: the write of the line after the
  record of the run (`checks_criteria.red`'s caller in the landing, through the forge's edit of a
  description), `verdict.verdict` of the board's panel, and `merging.proposed_wait`. The write
  asks `review_owed.owed` (`review.changed`), and the views and `proposed_wait` ask the record
  (`review_owed.seen`, `shows_green`); none of them asks the limit of two silent reads, which
  ends the reads (`review.renewal`), never the not green.
- **A short read of a later run covers what the review of the change under it covers.** Task 2
  owns it: the one place is `review_cover.covers`. `unmet`, `review.rounds`, `review.later_run`
  and `green_review.review` follow it through `unmet`; `review.newest` and `carry.newest` do not
  change.

## Decisions

- **A changed output is a changed masked digest, not any new run.** The other way, a short read
  after every clean rebase whose checks ran again, needs no mask but starts a reader in each of
  the 14 tasks of the measure above, also when nothing changed. The ask names "changed output".
  The mask errs on the safe side: an output that changes in a way the mask does not know (a random
  seed, a port, a timestamp, a time in a runner's form the mask does not list) starts one short
  read, and nothing makes an output that changed look the same unless the change is only the time
  the test took or a temporary folder of the run, in the forms "How it holds" lists (decision 9,
  the narrower mask, from criterion 3).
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

1. **The digest of what the test printed, and the file of the reviewer's bytes.** At the run of
   the criteria's tests, record on each test the digest of its whole branch output, masked line
   by line before the cut of the kept end, in a new key of `RedTest` beside the old ones; keep the
   whole branch output of a passing test longer than `TAIL` too (decision 10); name the branch
   files by that digest and write them through `kernel.files.write_whole` (decision 8); and after
   the record is written remove the branch files the record does not name, as "How it holds"
   says. Serves criteria 1, 3 and 4. Files:
   `src/lem/records/red.py`, `src/lem/app/landing/checks_red_run.py`,
   `src/lem/app/landing/checks_red_words.py`, `src/lem/app/landing/checks_criteria.py`, a model
   module for the mask under `src/lem/model/landing/`. Tests first: the mask is a pure function
   whose cases (pytest's `1 passed in 0.12s` and `1 passed in 0.31s`, unittest's `Ran 1 test in
   0.002s` and `Ran 1 test in 0.004s`, Lem's runner's `in 2 s, budget 150 s` and `in 3 s, budget
   150 s`, a run's place and a `tempfile` folder (`lem-test-ab12cd34`) under the system's
   temporary folder: each masked; `OK` and `OK (skipped=1)`, `1 passed` and `2 passed`, two
   timestamps, `timeout 2 s` and `timeout 3 s`, `/tmp/seed-41` and `/tmp/seed-42`, `/tmp/ran.log`
   and `/tmp/skipped.log`: each kept) a red test states before its code; and one case of the
   digest on a whole output longer than `TAIL` whose `OK (skipped=1)` comes before the kept end,
   with the whole output kept.
2. **The verdict bound to the output, and the short read of changed output.**
   `green_proof.evidence` takes the digest when the test has one; `review.decide` writes today's
   key in `Proved.evidence` and the output's key in a new key of `Proved` beside it;
   `green_proof.verdicts` and `reason` match by the new key for a test with a digest and by
   `evidence` otherwise; `review.later_run` is due on a run whose evidence the newest answered
   review's verdicts do not bind, and `review.renewal` owes it to an open pull request by the
   record, with no comparison of times; `review_cover.covers` gives a short read of a later run
   the cover of the review of the change under it; all as "How it holds" says.
   `review.LATER_RUN` and the docstrings of `green_proof`, `review`, `review_cover`,
   `review_brief.Brief` and `RedTest`/`Proved` say both causes. Serves criteria 1, 2 and 4. Files:
   `src/lem/model/landing/green_proof.py`, `src/lem/model/landing/review.py`,
   `src/lem/model/landing/review_cover.py`, `src/lem/records/red.py`, and
   `src/lem/app/landing/review_proof.py` (the evidence, and the whole file's path of decision 10).
   The case that proves it: Astra's skip on a copy of a clean carry, a review with a verdict on
   `OK`, then a run that prints `OK (skipped=1)`: the proof gives a reason and the short read is
   due; an answer of the short read that says it shows clears it; a second clean carry after
   that answer, with the same output, leaves the review held, with no `STALE` and no round (PR
   309's record, question 4 of the talk); a record of the release before (a test with no digest)
   keeps its verdict; a verdict the new code writes keeps in `evidence` the key that
   `green_proof.evidence` of the tag `v0.4.35` gives for its test. Tests after: where the cases
   sit depends on the shape of the due rule in `later_run`.
3. **The texts of the short read.** The stage and prompt texts say that the short read follows a
   failed run only: `skills/lem/stages/land.md` (the paragraph on a brief whose `later_run` is not
   null) and `skills/lem/prompts/review.md` (the paragraph "When `later_run` in the brief is not
   null"). Each says the two causes: a failed run and a later pass, or a later run whose output
   differs from the one the newest review read. In `review.md` the match of an entry of `reads`
   with the brief's `evidence` names the new key of `Proved` where the entry has one, and the
   short read of changed output reads the whole branch output when the brief gives its path
   (decision 10). `skills/lem/prompts/feature-review.md`, in its step 1, sends a brief whose `later_run` is not
   null to the short read of `review.md`, with its own steps 1 to 3 left out. The writer takes it.

4. **What an open pull request shows while the read is due** (decision 11). When the run of
   the criteria's tests is recorded on the proposed tip of an open pull request and
   `review.renewal` is due by changed output, write "not green: one read of new test output is
   due" into the pull request's description through the forge, without a change of `proposed`;
   the board's panel (`board/views/panel/verdict.py`) shows that line in place of the green, and
   `model/owner/merging.py`, `proposed_wait`, gives the new round's wait in place of "waits for
   your merge"; as "How it holds" says. Serves criterion 1. Files: the landing's write after the
   record (`src/lem/app/landing/checks_criteria.py` or its caller), `src/lem/board/views/panel/verdict.py`,
   `src/lem/model/owner/merging.py`. After task 2. Tests after: one case of the panel's line and
   of `proposed_wait` on a record with an open proposal and a run that `renewal` finds due.

## Seen outside the task

- A failed run followed by a pass on an open pull request's own commits shows the same green and
  "waits for your merge" while Lem refuses its merge (the talk's question 6, decision 11): a
  defect outside this task, over the bar of the ruling on defects outside the task ("confuse my
  users"), which the lead files as a `worth: later` item.

## What it will not verify

- A move back to the release before shows a pull request as that release judges it: a test that
  the newer release found skipped can show green again there, as it does today. The fix holds
  from this release on, and the two-release rule keeps the old key's meaning for the old reader.

- How often a real output changes by a random seed or a timestamp that the mask does not know:
  no record keeps the outputs of past runs, and each such case costs one short read, not a false
  green.
- A historical skip in a real merge: Astra's probe shows the rule, not a past false green.
- In a clean rebase, GitHub shows the old commits with the last proposal's green until the round
  proposes again; a person who merges there merges those old commits, as today. Lem's own call of
  green for the rebased commits comes only at that proposal, after the read.

## The bar

- tests/unit/landing/test_later_run_read.py: 3 tests removed, each held by cases that stay, to
  keep the suite at its budget of 1,181 (this task's tests add three functions).
  `test_this_release_reads_a_review_and_criteria_of_the_release_before`: held by
  `test_release_pair[c084-a-rich-record-of-before-reads-and-a-write-keeps-each-key-path]`, whose
  record of the release before has reviews with no `later_run` and criteria with no `failed`,
  and by `[c085-the-record-types-keep-each-key-tag-and-default-of-before]`.
  `test_a_later_passing_run_is_not_green_until_a_short_read_of_what_it_printed`: held by
  `test_a_later_run_after_the_checks_ran_again_on_lem_s_items_waits_for_the_short_read[items-after-the-review]`
  (a failed run, then a pass on the tip, leaves both criteria with no verdict) and by
  `test_proof_verdict[c019-one-verdict-for-each-test]` (with no failed run, a verdict for each
  test leaves none).
  `test_the_short_read_that_says_a_test_was_skipped_is_not_green_and_names_it`: held by
  `test_new_output_gets_one_short_read[the-read-says-it-was-skipped]` of
  `tests/unit/landing/green/test_proof.py`, whose short read says no and whose reason names the
  criterion and the reader's why (`green_proof.reason`, the same for both causes of the read), and
  by `[items-after-the-review]`, whose short read after a failed run is the verdict that counts.

## Plan talk

Who argued the plan: the reviewer, Codex `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml`
(status line: GPT 6.3 Astra high), one seat for the whole talk; the defender, Claude Code, Opus 5.5
at high (status line). Two families. Six turns, nine questions; the say-back agreed with the
criteria and the code, so there is no question 1. The turns are in `talk-turns.md` of the task's
folder.

The list, as the reviewer gave it:

2. **The kept file can hold another run's bytes under the record.** Repaired in 847ae8c81: the
   branch end's file is named by the digest, and the ends the record does not name are removed
   after the record. Held at the cause twice: a rerun of the recorded skip opens the same file and
   truncates it, and a full disk after the truncate leaves an empty file under the record (a full
   disk happened on this machine, `docs/plans/2026-11-28-full-run-takes-each-level-workers.md`);
   `prompts/review.md`, step 7, lets an empty file pass on the exits and the base output. The
   defender's refutation: today's `End.write` truncates in the same way on every run, and the
   repair does not widen it. **A design choice**: the plan's file named by its digest, written in
   place, against a write that cannot leave an empty file under a record. The ladder decided it at
   the gate: decision 8, the write whole through `kernel.files.write_whole`.
3. **The 64 KB cut comes before the mask.** Repaired in 847ae8c81: the digest is of the whole
   branch output, masked before the cut. Held at the cause twice: the reader still reads only the
   kept end, so a skip printed before it can be cleared unseen. The defender's refutation: every
   review reads that same kept end (`review_proof.told`, `checks_red_words.TAIL`), and criterion 1
   holds by the whole digest. **A design choice**: the kept end as the reader's page, against a
   reader who must see the changed line before it clears the test. The ladder decided it at the
   gate: decision 10, the whole output of a long passing test kept for the short read.
4. **After a short read, the next clean carry leaves `STALE`.** Repaired in 847ae8c81:
   `review_cover.covers` gives a short read of a later run the cover of the review of the change
   under it. Closed, layer over `carry.newest`, which takes only reviews of the change (existing
   code, `carry.py:newest`, `base_kept.py:marked`); the reviewer ran it on PR 309's record. Settled
   by the two, not checked by the review.
5. **`renewal` compares the proposal's time with a run's start.** Repaired in 847ae8c81: for
   changed output, `renewal` is due by the record, with no comparison of times. Closed, at the
   cause. Settled by the two, not checked by the review.
6. **An open pull request shows the old green while the read is due.** Open: what a person sees
   is not the two agents' to settle. The reviewer: `begin.again` keeps the proposal, and
   `board/views/panel/verdict.py` reads its green until the next proposal. The defender:
   `merge_step.allowed` refuses the merge while `phases.proposed_again` gives a round, as for a
   failed run today. The ladder took it to the experts, who split (Fable B, Astra none fits); the
   pick is decision 11, unsettled: B, task 4.
7. **A feature's review prompt sends the short read to the code.** Repaired in 847ae8c81: task 3
   changes step 1 of `prompts/feature-review.md`. Closed, at the cause. Settled by the two, not
   checked by the review.
8. **`review.md` sets `shows` false at a skip at once, with no base read.** Refuted: criterion 2
   limits what the reader may read, and its own example reason is the skip read from the branch
   (`prompts/review.md`, lines 119 and 120). Closed. Settled by the two, not checked by the review.
9. **What the mask counts as a time or a temporary folder.** Repaired in 847ae8c81 with a listed
   mask. Held at the cause: "timeout 2 s" against "timeout 3 s", `/tmp/seed-41` against
   `/tmp/seed-42`, and `/tmp/ran.log` against `/tmp/skipped.log` are masked, against criterion 3.
   No refutation. **A design choice**: the plan's mask against a narrower one (only the elapsed
   time of known runners; only folders the run made). The ladder decided it at the gate: decision
   9, the narrower mask, from criterion 3's own words.
10. **"Rules and their places" missed places.** Repaired in 847ae8c81: five rules, each with its
    owner task, its one place and the places that follow it. Closed; `review_brief.Brief`'s
    docstring added to task 2 at the close. Settled by the two, not checked by the review.

Mechanisms the repairs added: the digest-named branch end and the removal of the ends the record
does not name (question 2, at the cause by the reviewer's first word, then a design choice); the
cover of a short read through the review of the change (question 4, a layer over `carry.newest`,
cited existing code).

Raised, not argued:

- The owner's merge rows can ask the owner before the short read: on an open copy of PR 309 with
  a settled merge read and one key no verdict binds, `phases.due` gave `start`, but
  `model/owner/merging.py:proposed_wait` gave the owner's review and merge rows, and
  `board/duties/merge_wakes.py:own_step` gave None.
- `model/landing/record_step.py:reviewed` gave `propose` from `based.carried` with that key
  unbound; `app/landing/next_record.py:stepped` uses that row in the preparation.

No addition was refused as unpriced.

What changed in the plan: "How it holds" (the whole digest and the mask's list, questions 3 and 9;
the file of the reviewer's bytes, question 2; `renewal` by the record, question 5; the cover of a
short read, question 4; `feature-review.md`, question 7), "Rules and their places" (question 10),
the first decision (question 9), task 1 (questions 2, 3, 9), task 2 (questions 4, 5, 10), task 3
(question 7), and "What it will not verify" (question 3).
