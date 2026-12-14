# Settings

Lem reads its settings from four files. An unknown key, a wrong value or a table in the wrong file
stops Lem, and the message names the fix.

## The four files

`~/.config/lem/` is `$XDG_CONFIG_HOME/lem/` when you set that variable.

| File | Whose | In git | What it holds |
| --- | --- | --- | --- |
| `.lem/settings.toml` | the team's, for this repository | yes | the rules that guard a change, and the team's seats. `/lem init` writes it |
| `.lem/settings.local.toml` | yours, for this repository | no | your seats, a no to the [naps](#naps), the days of the old files on this computer, and whether you merge every task |
| `~/.config/lem/settings.toml` | yours, for every repository on this computer | no | your seats, and whether you merge every task |
| `~/.config/lem/machine.toml` | this computer's | no | what is true for the whole computer: the places of the landings and the test runs, the board server, the other computers and the correction queue |

## Which file wins

A setting that more than one file can hold comes from the nearest file that holds it:

1. `.lem/settings.local.toml`
2. `.lem/settings.toml`
3. `~/.config/lem/settings.toml`
4. Lem's default

This order holds for each seat, for `seats.fallback` and for `state.keep_days`. No other file
overrides `~/.config/lem/machine.toml`. `lem settings show` gives every value and, in `from`, the
file of each value, or "Lem's default".

`branch.land` does not come from the nearest file. When one of the three files says `"owner"`,
you merge every task, and `from` names the nearest file that says it. Your own two files can only
say `"owner"`. Before each merge, Lem reads `branch.land` one more time, as the last read before it
decides. A line that you write after that read counts from the next merge.

For each task, Lem reads `.lem/settings.toml` and `.lem/settings.local.toml` from your main
checkout, and `branch.land` of `~/.config/lem/settings.toml`.
A task branch cannot change the topics, the checks, the built files or who merges.

## The team's file that counts

Lem reads `.lem/settings.toml` as the base branch has it in a commit. The base is usually `main`:
Lem takes the default branch of origin, as your clone records it in `refs/remotes/origin/HEAD`.
When the committed file of that branch names another base in `branch.base`, such as `develop`,
the base is that branch. Lem reads the newer of two copies of the base: your local branch and
origin's copy. When each copy has commits that the other does not have, Lem reads your local
branch.

- When your main checkout is on another branch than the base, the file of that branch does not
  count. An edit counts after you merge it into the base and Lem fetches origin. Lem fetches
  origin when it starts a task and when it lands one.
- When your main checkout is on the base, an edit of the file that you did not commit counts
  immediately.
- While no other branch has a commit of the file, Lem is not set up yet, and the file of your
  checkout counts. `/lem init` commits the file on its own branch first.

`lem settings show` shows the values that Lem reads now. In `from`, a value of the base's file
shows the copy and its commit, such as `main@cafe0d906:.lem/settings.toml`. `notice` tells you
when Lem reads a commit and not the file of your checkout.

### When Lem cannot read the file

Lem never reads the file of your checkout in place of the base's file. Each command that needs the
settings stops with the code `settings-base`. Its `why` starts with one of these messages, here
with example branch names, and its `fix` gives the commands. After the repair, run your command
again.

- **"Lem cannot tell the main branch: git has no record of origin's default branch"**. A
  repository that you made with `git init` and a push has no record until a `git fetch origin`
  with no branch name.
  Run `git remote set-head origin --auto`. With no origin, run `git remote add origin URL` first.
  When git answers "Not a valid ref", run `git fetch origin`, then the first command again. When
  git still gives that answer, your clone fetches only some branches. Run
  `git remote set-branches --add origin BRANCH`, with the branch that
  `git ls-remote --symref origin HEAD` names. Then run `git fetch origin` and
  `git remote set-head origin --auto`.
- **"origin's default branch is BRANCH, and neither BRANCH nor origin/BRANCH holds a committed
  .lem/settings.toml"**. Merge the file into that branch, or run
  `git remote set-head origin OTHER` for the branch that has the file.
- **"main:.lem/settings.toml names 'gh-pages' as branch.base, and gh-pages holds no
  .lem/settings.toml"**. Commit the file on the branch that it names, or name a base that has the
  file.
- **"main's file names develop as the base, and develop's file names main"**. Commit
  `branch.base = "develop"` in the file on `develop`, or merge `main` into `develop`.
- **"git cannot read .lem/settings.toml as main has it committed"**, then the words of git. When
  git says "dubious ownership", run the `git config --global --add safe.directory PATH` line that
  git gives. For an object that git lost, run `git fetch --refetch origin`. This command cannot
  get back a commit that you did not push. `git fsck --full` shows what is lost.

The [load fence](#checks) reads `checks.tests` from the same file. When Lem cannot read the file,
the fence lets each command run, and the next `lem` command that reads the file stops with the
message.

## Change a setting

Edit and commit `.lem/settings.toml` yourself. For the other three files,
`lem settings set KEY VALUE --local`, `--home` or `--machine` writes one line of
`.lem/settings.local.toml`, `~/.config/lem/settings.toml` or `~/.config/lem/machine.toml`. KEY is
`TABLE.KEY`, as in the tables below, such as `load.slots`. VALUE `default` removes the line. The
other lines and the comments of the file stay. Lem checks all the settings with the new line
before it writes it. A wrong value in any file stops the command, and the file stays as it was.
When the file is a link, for example to your dotfiles, Lem writes into the file that the link
points to, and the link stays. If the folder of that file is not there, Lem stops and writes
nothing. Make that folder or remove the link, then run the command again.
To set a [seat](#seats) for this repository on this computer, write its line under `[seats]` in
`.lem/settings.local.toml`. For every repository on this computer, write it in
`~/.config/lem/settings.toml`. `lem settings set seats.reviewer codex/gpt-6.3-astra:high --local`
writes the same line.

## Where each table is valid

Lem refuses a table in a file where it is not valid, and the message names the file where it is
valid.

| Table | `~/.config/lem/machine.toml` | `~/.config/lem/settings.toml` | `.lem/settings.toml` | `.lem/settings.local.toml` |
| --- | --- | --- | --- | --- |
| `[load]`, `[serve]`, `[peers]`, `[handoff]`, `[corrections]` | yes | no | no | no |
| `[seats]` | no | yes | yes | yes |
| `[ask]`, `[auto_pick]` | no | yes | no | no |
| `[flow]`, `[checks]`, `[built]`, `[paths]`, `[tracker]`, `[jev]` | no | no | yes | no |
| `[branch]` | no | only `land = "owner"` and `explainer = false` | yes | only `land = "owner"` and `explainer = false` |
| `[naps]` | no | no | yes | only `on = false` |
| `[state]` | no | no | yes | yes |

## `.lem/settings.toml`

The settings of the team, in git. `/lem init` writes this file.

### `[paths]`

Paths are relative to the root of the repository.

| Setting | Default | Use |
| --- | --- | --- |
| `paths.plans` | `"docs/plans"` | the folder of the plans |
| `paths.plan_file` | `"YYYY-MM-DD-<slug>.md"` | the name of a plan file. The plan of the end of a [feature in parts](features.md) puts `<slug>--end` in the place of `<slug>` |
| `paths.rulings` | `"docs/rulings.md"` | the file of your rulings: `- **The rule in one sentence.** (YYYY-MM-DD)` under the `##` heading of its group |

### `[branch]`

| Setting | Default | Use |
| --- | --- | --- |
| `branch.base` | `/lem init` writes the default branch | the branch that a task starts from and lands on |
| `branch.land` | `"agent"` | who merges. With `"agent"`, Lem merges a [safe change](merge.md#the-merge-review). With `"owner"`, you merge every pull request. Your own file can also say `"owner"` ([Which file wins](#which-file-wins)). For one task, `/lem hold-merge` gives the merge to you |
| `branch.one_lab` | `"agent"` | who merges when experts of one model family, and no second family, settled a [decision in doubt](when-lem-needs-you.md#a-decision-in-doubt). This is one expert alone, as on a computer with no Codex, or two seats of one lab. With `"agent"`, the pull request stays green and says that one lab settled it. With `"owner"`, it is not green, and you merge it. `branch.land = "owner"` still makes each merge yours. A change of the value counts from the next proposal of a pull request. Lem does not check that the experts use other models than the builder |
| `branch.history` | `"squash"` | what lands. `"squash"`: one commit. `"keep"`: the commits of the branch |
| `branch.protected` | `[]` | the branches where Lem lands, pushes and deletes nothing, also a task's own branch that you add later |

### `[checks]`

During the build, each agent runs only the tests of its own change. Before the pull request, Lem
runs the commands below one time, in the worktree of the task. When you change `checks.commands` or
`checks.serial`, a task whose checks passed runs them again before its pull request and its merge.

| Setting | Default | Use |
| --- | --- | --- |
| `checks.commands` | `[]` | your tests, the whole suite. Add a linter only when no git hook runs it. With no command, only the task that adds one can land |
| `checks.tests` | `[]` | the start that each run of your tests shares, such as `"uv run pytest"` or `"go test"`. The words that pick a part of the suite stay out. Lem does not run these. A Bash command of a task's agent that starts with one is a test run. A part of its shell line that starts with one is a test run too. A test run runs as `lem fence -- COMMAND`, which takes a place of the test runs (`load.slots`). The load fence holds the command as typed and gives the agent that line. With `load.slots = 0` it holds no command. With no entry, the fence holds no command, and `lem doctor` says so |
| `checks.serial` | `[]` | the tests that two tasks cannot run at the same time, such as an end-to-end suite with fixed ports. They run after `checks.commands`, one task at a time |
| `checks.setup` | `[]` | what a new worktree needs before its tests can run, such as `"uv sync"` or `"npm ci"`. Lem runs it again each time a landing or a feature's sync brings new commits of the base into the worktree, whatever files they change. Each command must be safe to run again. When a command fails there, the landing or the sync stops and names the command and `setup.log`, and the next run runs the setup again |

Lem has no secret scan. Put your own scanner in the Git pre-push hook of your repository. Set it to
read each commit that a push sends, not only the last one. Lem pushes the branch of a task from the
worktree of the task, and each push runs the hook. Lem never skips the hook, and never installs or
changes it. When `core.hooksPath` names a relative folder, the hook runs only when the worktree has
that folder. The worktree has it when the branch tracks the folder, or when `checks.setup` makes
it. An absolute path is the same in each worktree. When the hook refuses, no branch and no pull
request go to the remote. The session of the task then stops and tells you the words of the hook.

Set your scanner to show the file, the line and the commit of a secret, and never its value. Lem
gives all the output of the hook to the agent of the session, and removes no value from it. The
agent sends the words to the service of its model. Lem keeps them in the places where it keeps a
message of the agent:

- a question in the folder of the task in `.lem/state/`
- the thread of the task in your Inbox
- the [pull request](pull-request.md#what-it-says) of an autonomous task
- when [the correction queue](night.md#the-correction-queue) is on, `corrections.jsonl` in
  `.lem/state/` and the Jev model

### `[built]`

A built file is a file in git that a command writes, such as a script that a bundler makes. When
two tasks change its sources, both change the built file, and the rebase of the second task stops
on a conflict in it. When the conflict at the rebase of a landing is in built files only, Lem runs
the command of each file. Lem adds the files that the command writes, and continues the rebase.
No builder starts. The checks run after the rebase, as for each landing, and the pull request
names each file that Lem built again, with its command.

This table is optional, and it is empty when no file names it. `/lem init` writes no line of it.

```toml
[built]
"skills/lem/assets/vendor/board-app.js" = "npm --prefix tools/board-kit ci && npm --prefix tools/board-kit run build -- --keep-icons"
```

- Lem runs a command with no question, only in the worktree of a task, at the rebase of its
  landing. Lem runs no command at a rebase or a merge that you do yourself.
- The command runs with `/bin/sh -c` at the root of the worktree.
- One command can be on more than one line, in a TOML string with three quotes. When two files
  have the same command, the command runs one time.
- Before the command, Lem removes each built file of the conflict. A command that does not write
  its file again fails.
- A command can write each file that this table names with that command. Lem stops the rebase,
  and a builder repairs the conflict, when the command fails, runs for more than five minutes or
  changes another file. Lem keeps the output of the command in a file of the task, and the
  message gives its path.
- When the conflict is also in a file that is not built, Lem runs no command, and a builder
  repairs the conflict.
- When the rebase skips a commit of the task because the base has its patch, Lem runs no
  command. A builder repairs the conflict with the rebase that applies each commit.

| Setting | Default | Use |
| --- | --- | --- |
| `built.PATH` | none | the command that writes the file at PATH. PATH is relative to the root of the repository |

### `[flow]`

| Setting | Default | Use |
| --- | --- | --- |
| `flow.topics` | `[]` | what must never go wrong, one sentence each: `"a customer is charged the wrong amount"`. `/lem init` proposes them from your code. A change that can affect one is careful |

### `[seats]`

A seat is one string, `agent/model:effort`, and the agent is `claude` for Claude Code or `codex`
for Codex. Each job of a task has its own seat, and each seat can name its own agent and model.
Each seat takes `claude` or `codex`, except `seats.brainstorm`, which takes only `claude`. A seat
that you leave out keeps Lem's default, on Claude Code. Write all three parts, except in
`seats.session`, `seats.merger`, `seats.builder`, `seats.tester` and `seats.writer`, where a part
that you leave out takes the default of the agent. A persona names its own seats in the
frontmatter of its file, in the same form: `seats: ["claude/opus:high"]`. A persona file without
it uses the seats of the panel.

This example puts the session of each task and its builder on Codex, and its writer on Claude
Code. The other jobs keep Lem's default:

```toml
[seats]
session = "codex/gpt-6.2-sol:high"
builder = "codex/gpt-6.2-sol:high"
writer = "claude/opus:high"
```

A Codex seat needs the steps of [Set up Codex](install.md#set-up-codex).
`lem seat show <task> builder` gives the agent, the model and the effort of the builder of a task,
and where its seat comes from. In place of `builder`, the command also takes `session`,
`planner`, `tester`, `writer`, `reviewer`, `merger` and `brainstorm`. With no line for the builder, the tester or the writer, Claude Code starts that
agent with the model and the effort of its agent file: your own `.claude/agents/lem-builder.md`,
`lem-tester.md` or `lem-writer.md` when the repository has it, else Lem's. A line in a settings
file takes the place of that model. The investigator and the scout use the seat of the builder.

The **plan talk** comes before the build of a careful plan, or of a plan with more than three
parts. The planner defends the plan, and the reviewer argues against it.

When the reviewer, the planner, the merge agent, the builder, the tester or the writer gives an
error, `seats.fallback` starts in its place, and the task goes on. An error is a missing program,
login or model, no tokens, or a usage limit. A slow agent is not an error. The
[details of the pull request](pull-request.md#what-it-says) name the seat that stood in, the seat
that failed and the error. For the merge agent, the pull request names them too. Green does not
change. With `fallback = false`, or when the fallback is the seat that failed, the task waits for
you. Type "go on" in its session, and Lem tries the seat again.

The [brainstorm](flow.md#the-brainstorm) runs on `seats.brainstorm` in a session beside the session
of the task. When its agent gives an error as it starts, for example because your account cannot
use its model, `seats.fallback` starts it one more time, if the fallback is a `claude` seat and not
the same seat. Its first line names the model that runs it. Otherwise no brainstorm runs, the
session of the task tells you why, and the interview continues.

A seat line in `.lem/settings.toml` sets that seat for each person of the repository. It also
takes the place of the line in your `~/.config/lem/settings.toml`. Only your
`.lem/settings.local.toml` can change it for you. Lem 0.4.31 and older releases stop with an
error when one of their settings files holds `seats.builder`, `seats.tester` or `seats.writer`, or
a `codex` seat in `seats.session` or `seats.planner`. Lem 0.4.27 and older releases also stop for
`seats.brainstorm`. Thus such a line in the file of the team stops each person of the repository
who has such a release, until that person [updates](update.md). Before
you commit such a line, make sure that each computer of the team has the newer release.

| Setting | Default | Use |
| --- | --- | --- |
| `seats.reviewer` | `"claude/opus:high"` | the reviewer of the plan talk. `/lem init` writes `"codex/gpt-6.3-astra:high"`, or `"claude/opus:high"` without Codex |
| `seats.planner` | `"claude/opus:high"` | the planner of the plan talk |
| `seats.merger` | `"claude/opus:high"` | the merge agent |
| `seats.session` | `"claude/opus:high"` | the agent of the session of each task, which leads the task in its agterm session. A shape that runs `here`, in your own session, uses the model of your session |
| `seats.builder` | none: the model and the effort of `lem-builder.md`, on Claude Code | the builder of each part of a plan, the builder of the fast track, the investigator and the scout |
| `seats.tester` | none: the model and the effort of `lem-tester.md`, on Claude Code | the tester, which writes the tests of a task |
| `seats.writer` | none: the model and the effort of `lem-writer.md`, on Claude Code | the writer, which brings the documents of a task in line with its change |
| `seats.experts` | `["claude/fable:high", "codex/gpt-6.3-astra:high"]` | one or two experts for a decision in doubt. Only the experts whose agent is on your computer answer: with the default seats and no Codex, one answers alone. Experts of one lab, also one alone, settle a decision by `branch.one_lab`. The same seats check the acceptance criteria against the code before your yes |
| `seats.brainstorm` | `"claude/fable:high"` | the agent of the [brainstorm](flow.md#the-brainstorm) before the interview. Only `claude`: Lem refuses another agent, because the brainstorm runs in Claude Code only |
| `seats.fallback` | `"claude/opus:high"` | the seat in place of a reviewer, planner, merge agent, builder, tester or writer that gives an error. In the check of the criteria, it takes the place of an expert that cannot start or that fails. As a `claude` seat, it also starts a brainstorm whose seat cannot start. `false` turns it off |

### `[naps]`

A nap is an optional agent that reads the recent tasks, and leaves a note for the retro.

| Setting | Default | Use |
| --- | --- | --- |
| `naps.on` | `false` | `true` turns the naps on |

### `[state]`

Lem keeps the files of its work in `.lem/state/`, which git does not see. Each hour, the board
server removes from it the files that no later step of Lem reads.

A task that landed, was answered or was dropped is an ended task. One hour after its cleanup, an
ended task keeps only the files that a later step of Lem reads. Each event of the task, each start
or act of its session and each new file write in its folder starts the hour again. The task keeps:

- `task.json`, `task.md`, `criteria.md`, `session.md`, `report.md`, `merge-review.md`, its notes,
  its handoff, the reports of its agents, its answer, and its reviews with their results.
- The log of each check that failed in a run. The log of a check that passed goes. When the
  record of a check that failed does not name its log, the task keeps each log that the record
  does not name.
- Its explainer pages with the record of each pull request's page, the documents of its safety
  stops, your pictures with a before and an after, and each picture that your request or a
  document from this list names.
- Each question that waits for your answer, and each question for your Inbox that did not get to
  the Inbox.
- Each file or folder that the report, the merge review or the answer of any task names.

A dropped task also keeps all that `/lem resume` reads: its notes, its pages, its pictures and its
brief. All other files go, such as the transcripts of the review agents, the drafts and the
files of the experts. `task.json` does not change.

An ended task with no new activity for `state.keep_days` days keeps only a small record. The
record holds its state, its request, its approved criteria with the changes after your yes,
`criteria.md`, its pull request, its ticket, `merge-review.md` and its explainer pages. Its events become one summary event. The
board still shows the task in Done and its whole [Artifacts page](board.md#the-views), and its
Overview tells you what stayed. A retro or a nap then finds no report of the task, and of its
decisions only the changes to its criteria. `/lem resume` cannot start a dropped task again. Type `/lem` and its request to start
a new task. The same limit applies to unused files of expert questions, persona panels, naps and
copies of personas. A persona panel of a task that is not ended stays.
`lem prune --dry-run --days 7` shows what a number removes, and changes nothing.

| Setting | Default | Use |
| --- | --- | --- |
| `state.keep_days` | `30` | the days after the last event of a task, or the last write of a folder, after which its old files go. A whole number, `1` or more |

### `[jev]`

Lem asks the Jev decision model one time about each defect outside the task that an agent calls
under the [bar](pull-request.md#what-lem-saw-outside-the-task). For a line of the report of a
builder or of the polish pass, and for an item with `worth: no` that a person filed, Lem asks
before the review. For a defect that the review calls under the bar, `lem land file` asks before
its commit. For a line of the notes, and for an item that no step before asked about, Lem asks
before the pull request. Jev gives a score for whether the defect is over the bar. In the details
of the pull request, the line of each defect under the bar, of each item with `worth: no` and of
each line of the notes shows the score. When the score is high, `lem land file` writes an item
with `worth: later` for the defect. When the score is low, it writes no item. Before the review,
a line with a high score stops the step one time, and the agent files an item for the defect or
keeps the line with its reason. An item with a high score stops the step until the agent changes
the item or gives the reason in it.
Before the pull request, the step stops one time, and the agent looks at the defect again. Before an agent files a defect,
Lem also asks which items of the backlog can hold the same defect. Each question sends the place, the title and the text of
the defect to the provider of the model. The second question also sends the title, the place and
the first line of each item. Lem sends nothing when your computer has no `JEV_API_KEY`.

| Setting | Default | Use |
| --- | --- | --- |
| `jev.findings` | `true` | `false` sends no defect and no item of this repository to the model. The line of the defect then says "Jev: not asked (off in the settings)" |

### `[tracker]`

Leave this table out with no tracker. [Start from a ticket](tickets.md) tells you how to fill it.

| Setting | Default | Use |
| --- | --- | --- |
| `tracker.kind` | required | `"linear"` or `"github"`, the one key of the table |

## `.lem/settings.local.toml`

Git does not track this file. It holds your settings for this repository on this computer:
`[seats]`, `[naps]` with only `on = false`, and `[state]` with only `keep_days`. Each has the form
of its table above. It can also hold `[branch]` with only `land = "owner"` and
`explainer = false`, which Lem ignores, as in `~/.config/lem/settings.toml`.
`lem settings set branch.land owner --local` makes you merge every task of this repository on
this computer.

## `~/.config/lem/settings.toml`

Your settings for every repository on this computer.

| Setting | Default | Use |
| --- | --- | --- |
| `seats.reviewer`, `seats.planner`, `seats.merger`, `seats.session`, `seats.builder`, `seats.tester`, `seats.writer`, `seats.experts`, `seats.brainstorm`, `seats.fallback` | as in [`[seats]`](#seats) | each seat and the fallback, in the form of [`[seats]`](#seats) |
| `ask.style`, `ask.size`, `ask.review`, `ask.browser`, `ask.status` | `"refined"`, `"auto"`, `"auto"`, `false`, `{asking = ["blocked"], answered = ["active"]}` | no effect. Lem loads the table and reads none of its keys, and `lem doctor` names it as a note. A question of a task has one place ([How a task asks you](when-lem-needs-you.md#how-a-task-asks-you)), and no other setting takes the place of this table. You can remove it |
| `auto_pick.on`, `auto_pick.minutes`, `auto_pick.while_active` | `false`, none, `false` | no effect. Lem loads the table and reads none of its keys, and `lem doctor` names it as a note. No time makes Lem take an option for you ([When you do not answer](when-lem-needs-you.md#when-you-do-not-answer)), and no other setting takes the place of this table. You can remove it |
| `branch.land` | none | `"owner"`, the one value here: you merge every task of every repository on this computer. `lem settings set branch.land owner --home` writes it |
| `branch.explainer` | none | ignored. Lem reads `false`, the one value here, and does nothing with it: the criteria, a changed criterion, a breaker and each pull request get their [explainer page](when-lem-needs-you.md#the-explainer-page). Only this file and `.lem/settings.local.toml` can hold it. While it is there, `lem doctor` says so and gives `lem settings set branch.explainer default --home`, or `--local` for `.lem/settings.local.toml`. Remove the line |

## `~/.config/lem/machine.toml`

The settings of this computer, for every repository on it.

| Setting | Default | Use |
| --- | --- | --- |
| `load.start` | `40` | no effect. Lem loads the key and reads it nowhere, and `lem doctor` names it as a note. A free place and its turn decide when a landing or a test run starts (see `load.slots`), and the load of the computer does not. No other setting takes the place of this key. You can remove it |
| `load.slots` | `1` | how many landings go at one time on this computer, and how many test runs: two counts of this one number. The landings are the checks of a landing or a sync, and the polish pass's check of the criteria when a criterion has a test. The test runs are `lem fence`, `lem serial` and `lem criteria red`. Each kind waits only for its own places and for its turn among the runs of its kind. A landing holds its place until its checks end. A test run that an agent starts holds its place until it ends or until its time limit of 30 minutes. At the limit, Lem stops the run and each process that it started, and the run fails with exit 124; `lem criteria red` is refused. A test run in Lem's own checks, such as the serial step of a landing, has no limit of its own. A landing's serial step lends its place while it waits for the serial lock. A feature sync keeps its place during a serial wait. A `lem serial` run that holds its own place also lends it. A landing's card then says "Its checks wait for the tests that run one at a time". When the lock and a place are free, the run takes both before the runs of its kind that wait. A test that runs another way is not counted. `1` is a choice for 10 cores (2026-12-12), where a run starts 4 test workers. It is not a measurement: measure your own. `none` writes `0`, which removes the two counts but not the time limit of a test run. Each take, free, loan and return of a place is one line of `places.log` in Lem's home folder. A take also counts the test runs of the repository that hold no place. `lem settings show` gives the count, the cores and the load now |
| `serve.port` | `4536` | the port of the board server |
| `serve.tailscale` | `false` | `true` opens the door: a second port of the board server, which only your Tailscale login reaches. `lem serve door on` and `lem serve door off` set it |
| `serve.tailscale_port` | `4537` | the port of that door |
| `peers.HOST` | none | the door port of another computer of the board, by its Tailscale name. `lem serve join HOST` and `lem serve leave HOST` write it |
| `handoff.tokens` | `600000` | no effect. Lem loads the table and reads none of its keys, and `lem doctor` names it as a note. The agent of the session of a task compacts it at its own limit, and no other setting takes the place of this table. You can remove it |
| `corrections.collect` | `false` | `true` turns on [the correction queue](night.md#the-correction-queue) in every repository on this computer |

## Other files of Lem

In git:

- `.lem/settings.toml`: the settings of your team.
- `.lem/profile.md`: the product. `.lem/personas/`: the people that a change affects.
- `.lem/lessons.md`: your corrections of how an agent does a step in this repository.
- `docs/rulings.md`: your decisions about what the product does, one bullet for each, which no
  agent reopens without asking you. A retro only proposes a ruling.
- `docs/plans/`, `docs/backlog/`: the plans, and work for later. [`[paths]`](#paths) can move the
  plans and the rulings.

Not in git:

- `.lem/settings.local.toml`: your settings for this repository on this computer.
- `.lem/worktrees/`: the worktrees of the tasks, and their probes. A probe is a second worktree
  of a task, `<task>.probe-N`, that the session of the task or one of its agents makes with
  `lem probe add <task>`. `lem probe remove <task>` removes it, and so does the cleanup at the end
  of the task. A phase of a task does not end while a probe of it stays.
- `.lem/state/`: the tasks, the board and the reviewer's items, on this computer only. Each hour,
  the board server removes the files of an ended task that no later step of Lem reads. The board
  server removes what is older than [`state.keep_days`](#state). It removes no branch, no worktree
  and no pull request. Four parts of it are for
  [your Inbox](when-lem-needs-you.md#what-lem-tells-you), and the board server removes none of
  them: `told/`, the record of each run that a message of the [review](night.md#the-review)
  attached, with a record of its message; `review/`, the findings of the review
  (`findings.json`), each of its messages (`sent.json`) and the page of each review
  (`page-N.html`); `notes.json`, the replies whose notes Lem took from the files of `told/`;
  `refuted-notes.json`, your notes on a refuted proposal whose item is gone.

In `~/.config/lem/`, for all repositories:

- `settings.toml` and `machine.toml`: the two files above.
- `workspaces.json`, `serve.json`, `serve.log`, `lem.log`: the repositories that the board server
  shows, the server, its output and the faults of Lem.
- `scan/`: the reports and records of [the scan](scan.md#what-it-writes). Lem does not remove
  them.
- `review/` and `proposals.lock`: the messages and the pages of
  [the review of the scan](scan.md#the-review-of-the-scan), and their lock. Lem does not remove
  them.
- `system-prompts/`: the instructions of Lem that each task session starts with, one file for each
  release that opened a task session. Lem does not remove them.
