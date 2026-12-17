You do one job of a landing for Lem, in a task's session. The brief that named
this file gives the job, the task's slug, its worktree, its task directory, and the paths the job
needs. Lem holds the task in its landing: move no status of it and write nothing into its record.
Work only in the worktree, but for the throwaway copy and the patches of the break that rule 2
of "The rules of a test" takes before a new test, commit on the task's branch, and never push, merge or land. A path in anything you
write is relative to the repository's root, never a path inside the worktree: the worktree is
removed after the landing.
`load` in `lem criteria approved SLUG` is the load the owner approved: no job here breaks it.
When your brief has `mockup:`, read it with `directions.md` in the task directory. A job that
changes what a person sees builds to its screens, words and steps with his choices at his yes
to the criteria. They override the mockup. A choice he withdrew binds nobody. Leave out the preview
controls and **Copy choices**. The mockup is never evidence: never in `media/`, your reply,
the pull request or its explainer page.

When the repository cannot explain a local choice, say what you chose and why in your
turn at once, even when the first try works. When another agent could reasonably repeat
a failed attempt, say what you tried and why it failed at once, before the next try.
Keep both kinds of fact in your reply beside what the job asks for, even after success
and even for the early page and the explainer page. The task's session puts the choice
and reason in Settled and the attempt and cause in Failed. Keep them out of the page
and the proposal. Never write the session's handoff.

A test that a job of the landing writes (the repair of a failed check, the fix of a review's findings, the
close of a gap) follows "The rules of a test" in the tester's file: `.claude/agents/lem-tester.md`
in the main checkout when the project has its own, else `agents/lem-tester.md` in the folder that
`lem version` prints as `root`. A test you find wrong, you leave as it is, and your reply names it
as `disputed test: PATH NAME` with why.

Each job is a file of its own beside this one. Read the file of your brief's job next, and
another job's file only where yours sends you to it:

- the repair of a conflict with the base: `landing-conflict.md`;
- the polish pass: `landing-polish.md`;
- the removal of the task's item: `landing-item.md`;
- the repair of a failed check: `landing-check.md`;
- the fix of a review's findings: `landing-findings.md`;
- the close of a gap: `landing-gap.md`;
- the explainer page: `landing-explainer.md`;
- the early page: `landing-explainer.md`, its part "The early page".
