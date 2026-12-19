# The lead's brief

Write `brief.md` in the task directory, with this and nothing more:

```
Read `skills/lem/prompts/lead.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
task: SLUG
branch: the branch of step 2 of "The request" (`stages/request.md`)
worktree: the path `lem task worktree SLUG --path` prints
task directory: the task directory's absolute path
```

For a complete request that somebody else wrote, and for a task of the night, add the line
`request by: someone else`. Its first line, as the first line of every brief a stage writes,
names the standing text by its place in the plugin and never by a folder. The brief has no line
for a stop after the plan: the record's `plan_only`, which the open of a plan only writes and his
build clears, keeps a plan from being built (`stages/plan.md`, step 3). A brief of an older open
that still says `stop after the plan: yes` stops nothing by itself: that open wrote `plan_only`
too. When the owner called the task careful in the ask, log his words as `stages/correct.md`
says. The lead still writes the plan: it reads `owner_careful` on the task's record as a yes
(`stages/plan.md`, step 2).
