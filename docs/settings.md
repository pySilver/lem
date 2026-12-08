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
| `~/.config/lem/machine.toml` | this computer's | no | what is true for the whole computer: the load limit, the board server, the other computers, the compaction and the correction queue |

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
When your main checkout is on another branch than the base, Lem reads
`.lem/settings.toml` as the newest commit of your base branch has it.

## Change a setting

Edit and commit `.lem/settings.toml` yourself. For the other three files,
`lem settings set KEY VALUE --local`, `--home` or `--machine` writes one line of
`.lem/settings.local.toml`, `~/.config/lem/settings.toml` or `~/.config/lem/machine.toml`. KEY is
`TABLE.KEY`, as in the tables below, such as `load.start`. VALUE `default` removes the line. The
other lines and the comments of the file stay. Lem checks all the settings with the new line
before it writes it. A wrong value in any file stops the command, and the file stays as it was.
For a seat, you can also tell Lem in your words: "use codex/gpt-6.2-sol:high as the reviewer
here". Lem writes the line, and tells you the seat and the file.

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
| `paths.plan_file` | `"YYYY-MM-DD-<slug>.md"` | the name of a plan file |
| `paths.rulings` | `"docs/rulings.md"` | the file of your rulings: `- **The rule in one sentence.** (YYYY-MM-DD)` under the `##` heading of its group |

### `[branch]`

| Setting | Default | Use |
| --- | --- | --- |
| `branch.base` | `/lem init` writes the default branch | the branch that a task starts from and lands on |
| `branch.land` | `"agent"` | who merges. With `"agent"`, Lem merges a [safe change](merge.md#the-merge-review). With `"owner"`, you merge every pull request. Your own file can also say `"owner"` ([Which file wins](#which-file-wins)). For one task, `/lem i-review` gives the merge to you |
| `branch.one_lab` | `"agent"` | who merges when experts of one model family, and no second family, settled a [decision in doubt](when-lem-needs-you.md#a-decision-in-doubt). This is one expert alone, as on a computer with no Codex, or two seats of one lab. With `"agent"`, the pull request stays green and says that one lab settled it. With `"owner"`, it is not green, and you merge it. `branch.land = "owner"` still makes each merge yours. A change of the value counts from the next proposal of a pull request. Lem does not check that the experts use other models than the builder |
| `branch.history` | `"squash"` | what lands. `"squash"`: one commit. `"keep"`: the commits of the branch |
| `branch.protected` | `[]` | the branches where Lem lands, pushes and deletes nothing, also a task's own branch that you add later |

### `[checks]`

During the build, each builder runs only the tests of its own change. Before the pull request, Lem
runs the commands below one time, in the worktree of the task. When you change `checks.commands` or
`checks.serial`, a task whose checks passed runs them again before its pull request and its merge.

| Setting | Default | Use |
| --- | --- | --- |
| `checks.commands` | `[]` | your tests, the whole suite. Add a linter only when no git hook runs it. With no command, only the task that adds one can land |
| `checks.tests` | `[]` | the start that each run of your tests shares, such as `"uv run pytest"` or `"go test"`. The words that pick a part of the suite stay out. Lem does not run these. A Bash command of a task's agent that starts with one is a test run. A part of its shell line that starts with one is a test run too. A test run runs as `lem fence -- COMMAND`, which takes a place of the computer (`load.slots`). The load fence holds the command as typed and gives the agent that line. With `load.slots = 0` it holds a test run only while the load is at or above `load.start`. With no entry, the fence holds no command, and `lem doctor` says so |
| `checks.serial` | `[]` | the tests that two tasks cannot run at the same time, such as an end-to-end suite with fixed ports. They run after `checks.commands`, one task at a time |
| `checks.setup` | `[]` | what a new worktree needs before its tests can run, such as `"uv sync"` or `"npm ci"`. Lem runs it again each time a landing or a feature's sync brings new commits of the base into the worktree, whatever files they change. Each command must be safe to run again. When a command fails there, the landing or the sync stops and names the command and `setup.log`, and the next run runs the setup again |

Lem has no secret scan. To scan for secrets, put your own scanner in the Git pre-push hook of your
repository. Set the hook to read each commit that a push sends, not only the last one. A secret
that one commit adds and a later commit removes is still in the branch.

Lem pushes the branch of a task from the worktree of the task, and each push runs your pre-push
hook. Lem never skips the hook, and never installs or changes it. With no `core.hooksPath`, a hook
in `.git/hooks` runs in each worktree. When `core.hooksPath` names a relative path, git looks for
that folder in the worktree. The worktree has the folder only when it is a folder that the branch
tracks in git, or when `checks.setup` makes it. An absolute path is the same in each worktree. When
the worktree does not have the folder, the push runs no hook and no scan, and Lem gives no warning.

When the hook refuses the push of the landing, no branch and no pull request go to the remote. The
session of the task stops and tells you the words of the hook
([How a task asks you](when-lem-needs-you.md#how-a-task-asks-you)). When the cause is gone from
each commit that holds it, the step runs again.

Lem also pushes the branch of a [feature](features.md#what-lem-does): when it cuts the branch, and
after it merges the base into it. When the hook refuses one of these pushes, the refusal holds the
words of the hook too. Its fix tells the session to correct what git names and to do the step
again. It does not tell the session to ask you.

Set your scanner to show where it found a secret: the file, the line and the commit. Do not let it
show the value of the secret. Lem gives all the output of the hook to the agent of the session in
its refusal, and removes no value from it. Lem writes the refusal in no file: it is only in the
JSON that the command prints to the session. `lem.log` keeps only the faults of Lem, and the
record of the landing keeps a refused merge, not a refused push. The agent sends what it reads to
the service of its model, so the words go out of your computer. When the session tells you the
words in a question, Lem keeps that question in the folder of the task in `.lem/state/`. A
question of the Inbox also goes to the thread of the task in your Inbox. In a task that goes
alone, Lem takes the recommended option of the question, and the
[pull request](pull-request.md#what-it-says) shows the question with that decision.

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

A seat is one string, `agent/model:effort`. `seats.reviewer`, `seats.merger`, `seats.fallback` and
each of `seats.experts` take `claude` or `codex`. `seats.planner` and `seats.session` take only
`claude`. Write all three parts, except in `seats.merger` and `seats.session`, where a part that
you leave out takes the default of the agent. A persona names its own seats in the frontmatter of
its file, in the same form: `seats: ["claude/opus:high"]`. A persona file without it uses the
seats of the panel.

The **plan talk** comes before the build of a careful plan, or of a plan with more than three
parts. The planner defends the plan, and the reviewer argues against it.

When the reviewer, the planner or the merge agent gives an error, `seats.fallback` starts in its
place, and the task goes on. An error is a missing program, login or model, no tokens, or a usage
limit. A slow agent is not an error. The pull request names the seat that stood in, the seat that
failed and the error, and green does not change. With `fallback = false`, or when the fallback
cannot stand in, the task waits for you. Type "go on" in its session, and Lem tries the seat again.

| Setting | Default | Use |
| --- | --- | --- |
| `seats.reviewer` | `"claude/opus:high"` | the reviewer of the plan talk. `/lem init` writes `"codex/gpt-6.2-sol:high"`, or `"claude/opus:high"` without Codex |
| `seats.planner` | `"claude/opus:high"` | the planner of the plan talk |
| `seats.merger` | `"claude/opus:high"` | the merge agent |
| `seats.session` | `"claude/opus:high"` | the agent of the session of each task |
| `seats.experts` | `["claude/fable:high", "codex/gpt-6.2-astra:high"]` | one or two experts for a decision in doubt. Without Codex, one answers alone. Experts of one lab, also one alone, settle a decision by `branch.one_lab`. The same seats check the acceptance criteria against the code before your yes |
| `seats.fallback` | `"claude/opus:high"` | the seat in place of a reviewer, planner or merge agent that gives an error. In the check of the criteria, it takes the place of an expert that cannot start or that fails. `false` turns it off |

### `[naps]`

A nap is an optional agent that reads the recent tasks, and leaves a note for the retro.

| Setting | Default | Use |
| --- | --- | --- |
| `naps.on` | `false` | `true` turns the naps on |

### `[state]`

Lem keeps the files of its work in `.lem/state/`, which git does not see. Each hour, the board
server removes the old files from it. An ended task with no new activity for `state.keep_days` days
keeps only a small record. The record holds its state, its request, its pull request, and the
files for its ticket and for `/lem resume`. Its events become one summary event. The board still
shows the task in Done, and its Overview tells you what stayed. A retro or a nap then finds no report and no decisions of
the task, and `/lem resume` cannot start a dropped task again. Type `/lem` and its request to start
a new task. The same limit applies to unused files of expert questions, persona panels, naps and
copies of personas. `lem prune --dry-run --days 7` shows what a number removes, and changes nothing.

| Setting | Default | Use |
| --- | --- | --- |
| `state.keep_days` | `30` | the days after the last event of a task, or the last write of a folder, after which its old files go. A whole number, `1` or more |

### `[jev]`

Lem asks the Jev decision model one time about each defect outside the task that an agent calls
under the [bar](pull-request.md#what-lem-saw-outside-the-task). For an item that an agent filed,
Lem asks before the review. For an item that `lem land file` writes, Lem asks before its commit.
For a line of the notes, and for an item that no step before asked about, Lem asks before the
pull request. Jev gives a score for whether the defect is over the bar. The line in the pull
request of each item with `worth: no`, and of each line of the notes, shows the score. When the
score is high, `lem land file` writes the item with `worth: later`. Before the review, the step
stops until the agent changes the item or gives the reason in it. Before the pull request, the
step stops one time, and the agent looks at the defect again. Before an agent files a defect,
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
`explainer = false`, as in `~/.config/lem/settings.toml`.
`lem settings set branch.land owner --local` makes you merge every task of this repository on
this computer.

## `~/.config/lem/settings.toml`

Your settings for every repository on this computer.

| Setting | Default | Use |
| --- | --- | --- |
| `seats.reviewer`, `seats.planner`, `seats.merger`, `seats.session`, `seats.experts`, `seats.fallback` | as in [`[seats]`](#seats) | each seat and the fallback, in the form of [`[seats]`](#seats) |
| `ask.style`, `ask.size`, `ask.review`, `ask.browser`, `ask.status` | `"refined"`, `"auto"`, `"auto"`, `false`, `{asking = ["blocked"], answered = ["active"]}` | parked. Lem reads the table and does nothing with it. A question of a task has one place ([How a task asks you](when-lem-needs-you.md#how-a-task-asks-you)). In a talk, it is a line or a page at the Mac, and else your Inbox. Remove the table |
| `auto_pick.on`, `auto_pick.minutes`, `auto_pick.while_active` | `false`, none, `false` | parked. Lem reads the table and does nothing with it: no time makes Lem take an option for you ([When you do not answer](when-lem-needs-you.md#when-you-do-not-answer)). Only your "go alone" or "busy" does ([When you go away](when-lem-needs-you.md#when-you-go-away)). While `auto_pick.on = true`, `lem doctor` says so and gives `lem settings set auto_pick.on false --home` |
| `branch.land` | none | `"owner"`, the one value here: you merge every task of every repository on this computer. `lem settings set branch.land owner --home` writes it |
| `branch.explainer` | none: the page comes | `false`, the one value here: a merge that is yours comes to your Inbox with no explainer page and no line about it. Without this key, the task's session makes the page, and the message waits for it 20 minutes at most. Only this file and `.lem/settings.local.toml` can hold it. `lem settings set branch.explainer false --home` writes it |

## `~/.config/lem/machine.toml`

The settings of this computer, for every repository on it.

| Setting | Default | Use |
| --- | --- | --- |
| `load.start` | `40` | the load average under which a counted test run starts (see `load.slots`). `none` writes `0`, which removes the limit. `lem settings show` gives the load now |
| `load.slots` | `2` | how many counted test runs go at one time on this computer. Lem counts the checks of a landing or a sync, the polish pass's check of the criteria, `lem fence` and `lem serial`. Each holds its place until it ends, and a landing goes first. A test that runs another way is not counted. `2` is a guess for 10 cores, where a run starts 4 test workers; measure your own. `none` writes `0`, which removes the count. Each take and each free of a place is one line of `places.log` in Lem's home folder. A take also counts the test runs of the repository that hold no place |
| `serve.port` | `4536` | the port of the board server |
| `serve.tailscale` | `false` | `true` opens the door: a second port of the board server, which only your Tailscale login reaches. `lem serve door on` and `lem serve door off` set it |
| `serve.tailscale_port` | `4537` | the port of that door |
| `peers.HOST` | none | the door port of another computer of the board, by its Tailscale name. `lem serve join HOST` and `lem serve leave HOST` write it |
| `handoff.tokens` | `600000` | the tokens at which the session of a task compacts. `0` lets Claude Code compact at its own limit |
| `corrections.collect` | `false` | `true` turns on [the correction queue](install.md#the-correction-queue) in every repository on this computer |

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
- `.lem/worktrees/`: the worktrees of the tasks.
- `.lem/state/`: the tasks, the board and the reviewer's items, on this computer only. The board
  server removes what is older than [`state.keep_days`](#state). It removes no branch, no worktree
  and no pull request. Three parts of it are for
  [your Inbox](when-lem-needs-you.md#what-lem-tells-you), and the board server removes none of
  them: `digest.json`, the week of the last weekly digest; `told/`, each file of proposals that a
  retro sent, with a record of its message; `notes.json`, the replies whose notes Lem took from
  these files.

In `~/.config/lem/`, for all repositories:

- `settings.toml` and `machine.toml`: the two files above.
- `workspaces.json`, `serve.json`, `serve.log`, `lem.log`: the repositories that the board server
  shows, the server, its output and the faults of Lem.
- `busy.json`: your last "busy" or "back" on this computer, with its time and the computer that
  heard it first ([When you go away](when-lem-needs-you.md#when-you-go-away)). Each joined
  computer keeps the newer of the two words.
