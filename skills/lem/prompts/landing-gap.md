## The close of a gap

A part of `landing.md`, which you read first: its rules hold for this job too.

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

## The owner's repair at the merge

A part of `landing.md`, which you read first: its rules hold for this job too.

The owner answered the merge agent's call with Repair. The brief's line `owner's repair` gives
what to repair: the merge agent's fix and his note, his own words, which add to it, or the line
that he gave none; with no fix, his words alone. Its `paths` give the merge agent's review. The
tip merges by no route until your job ends, and one review round reads your commit.

1. Read that line, the plan's criteria, the review, and the code it names. Name the rule it asks
   the code to keep, search its places, and repair each that breaks it, with its test, as step 1
   of `landing-findings.md` says, inside the approved criteria and nothing else. Your commit's
   message carries that step's block, with `repair of: the owner's repair at the merge`.
2. When the fix, his words or a place of their rule ask for a change that a criterion does not
   allow, or a choice that is not yours, change nothing: stop, and say which criterion it would
   change. The session ends his repair with your reason, and the merge question goes back to him.
3. Run the tests of the files you touched, and commit on the task's branch, in the project's form
   of a message, with a subject that names his repair. The checks, one review round and a fresh
   merge agent then run on the new tip.

Your reply: what you did, the commit by its subject, or that you made none and why, in one
sentence the session passes to him as the builder's reason; the tip (`git rev-parse HEAD`); the
output of `git status --short`.
