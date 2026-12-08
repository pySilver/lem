---
worth: later
where: src/lem/model/landing/review_cover.py:covers
added: 2026-12-08
---
# A clean rebase carries a criterion's verdict past a branch output no review read

The task `criterion-test-output-on-the-branch-kept` made the review read what a criterion's test
printed on the branch, and take no proof from a test it shows was skipped. One path stays open: a
clean rebase carries the review and its verdicts to the new tip (`review_cover.covers`,
`carry.source`), and the branch output of the run on that tip is read by no review. The run, as
decision 14 of that task's log derives it (no task record shows it):

1. Task gift-note's criterion 2 is held by `sh tests/gift_note.sh`, which loads the new module,
   then runs.
2. The review reads the run: on the base it fails (exit 1, the module is missing), on the branch
   it passes (exit 0); it says yes, and the pull request is green.
3. A teammate's commit on the base makes slow tests skip by default, and the test is marked slow.
   Origin's base moves, and the landing rebases the branch with no conflict.
4. The new run: on the base the test still fails at the missing module (exit 1); on the branch it
   exits 0, and its file `red/criterion-2.1-branch.log` says `1 skipped`.
5. The digest of the verdict (`green_proof.evidence`: the criterion, the command, the files, the
   exit on the base, whether the branch output was kept) is the same, so the review's yes and the
   merge agent's read carry, and the change merges with a test that did not run.

It needs a skip that the base brings and a test that fails on the base before it reaches the
skip; a skip setting that fires on the base side too is refused, since `checks_red.problem_of`
refuses a test that exits 0 there. How often it happens is not measured (the plan's Decisions).

The options the plan weighed (its `## Plan talk`, question 1, and its `## Decisions`; decision 14
of the task's log), and their costs as stated there:

- A. Keep: the carried verdict stands after a clean rebase, a stated limit of the plan. Its cost
  is this hole; the docstring of `green_proof.py` takes the same limit for the base's words.
- B. A clean rebase drops each verdict: the request is not green until a new review, and no
  review starts by itself. It fires on every clean rebase (decision 14).
- C. A clean rebase whose new run no review read makes a new review due. It fires on every clean
  rebase (decision 14), and the dialectic confirmed one break: through `green_review.uncovered`,
  its reason in `review.unmet` ends an approved task's standing merge when both review rounds are
  used, against the ruling that the approval stands through a moved base.
- D. A fresh merge agent reads the new run's branch output after a clean rebase, and calls the
  owner when it shows the test did not run. It adds an agent on every clean rebase and gives
  nothing on the owner's own merges, where a fresh read is ruled out.
- Astra's variant: a reviewer reads the new outputs inside the recheck, outside the review
  rounds. The plan calls it a design outside that task's criteria, and states no cost for it.

The plan picked A, and no level of the ladder settled it: the personas split (developer C,
teammate D), the experts split (Fable A, Astra none of the four), and the lead kept the plan's
decision, since B and C end a standing approval and D gives nothing on the owner's merges.
