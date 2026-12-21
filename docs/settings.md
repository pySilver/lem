# Settings

Run `lem settings show` to check each value. Look in `from` for its source.

## Which file wins

For each key, Lem uses the first value it finds in the files below. If you omit the key, Lem uses the default.
**If any file sets `branch.land = "owner"`, you merge every task.**

| File | What you can set | How to change it |
| --- | --- | --- |
| `.lem/settings.local.toml` | Your seats, `state.keep_days`, `naps.on = false` or `branch.land = "owner"` here | `lem settings set KEY VALUE --local` |
| `.lem/settings.toml` | [Team settings](#lemsettingstoml) | `/lem init` writes it. Edit and commit it in Git. |
| `~/.config/lem/settings.toml` | Your seats or `branch.land = "owner"` for all repositories | `lem settings set KEY VALUE --home` |
| `~/.config/lem/machine.toml` | [This computer’s settings](#configlemmachinetoml) only | `lem settings set KEY VALUE --machine` |

With `XDG_CONFIG_HOME`, Lem uses `$XDG_CONFIG_HOME/lem/`.
Use `TABLE.KEY` for `KEY`. The value `default` removes a line.
Lem keeps comments and edits the target of a link.
If `notice` appears, check `from` for the base and commit.

| To change | Example |
| --- | --- |
| The reviewer here | `lem settings set seats.reviewer codex/gpt-6.3-astra:high --local` |
| Reserve merges here | `lem settings set branch.land owner --local` |
| Reserve all merges | `lem settings set branch.land owner --home` |

## `.lem/settings.toml`

| Where you edit | When it counts |
| --- | --- |
| Main checkout on the base | An edit counts at once, even before you commit it. |
| Another branch | Merge into the base first. Lem fetches at task start and at the merge. |
| Task worktree | The branch cannot change its own topics, checks, built files or merge rules. |

### `[paths]`

| Key | Default | Use |
| --- | --- | --- |
| `paths.plans` | `"docs/plans"` | The plans folder, relative to the repository root. |
| `paths.plan_file` | `"YYYY-MM-DD-<slug>.md"` | The final plan of a [feature](features.md) uses `<slug>--end`. |
| `paths.rulings` | `"docs/rulings.md"` | Under each group, write `- **The rule in one sentence.** (YYYY-MM-DD)`. |

### `[branch]`

| Key | Default | Use |
| --- | --- | --- |
| `branch.base` | Default branch at `/lem init` | Tasks start from and land on this branch. |
| `branch.land` | `"agent"` | Lem [merges safe changes](merge.md#the-merge-review) unless you set `"owner"` or reserve one merge with `/lem hold-merge <task>`. |
| `branch.one_lab` | `"agent"` | With `"owner"`, a [decision by one model family](when-lem-needs-you.md#a-decision-in-doubt) makes the pull request **not green** and the merge yours. |
| `branch.history` | `"squash"` | Land one commit or set `"keep"` to keep the branch’s commits. |
| `branch.protected` | `[]` | Lem cannot push to, merge into or delete these branches. |

Set `branch.fix_link_case = true` on the base branch to permit [one link correction](merge.md#one-link-correction) on the fast track.
The default is `false`.

### `[checks]`

| Key | Default | Use |
| --- | --- | --- |
| `checks.commands` | `[]` | With no commands for the whole suite, only a task that adds one can land. |
| `checks.serial` | `[]` | List tests that must run one task at a time after `checks.commands`. |
| `checks.setup` | `[]` | Use repeatable commands such as `"uv sync"` or `"npm ci"` for new worktrees and new base commits. |
| `checks.tests` | `[]` | List command prefixes such as `"uv run pytest"` for [test limits](#configlemmachinetoml), without test names. |

If you change `checks.commands` or `checks.serial`, Lem runs the checks again.

Lem has no secret scanner. Add one to your Git pre-push hook.
Make the hook print only the file, line and commit. The agent sends all output to its model provider.
That output can also reach the task folder, the Inbox and an autonomous pull request.

### `[built]`

| Key | Default | Use |
| --- | --- | --- |
| `built.PATH` | None | Give the command for a path from the root, for example `"dist/app.js" = "npm run build"`. |

### `[flow]`

| Key | Default | Use |
| --- | --- | --- |
| `flow.topics` | `[]` | List what must never go wrong, one sentence each, to mark [careful changes](flow.md#careful). |

### `[seats]`

```toml
[seats]
session = "codex/gpt-6.2-sol:high"
builder = "codex/gpt-6.2-sol:high"
writer = "claude/opus:high"
```

| Key | Default | Use |
| --- | --- | --- |
| `seats.session` | `"claude/opus:high"` | Leads the task after any work you do `here` in your session. |
| `seats.planner` | `"claude/opus:high"` | Defends the lead’s plan in the plan talk before the build. |
| `seats.reviewer` | `"claude/opus:high"` | Reviews the plan in the plan talk before the build. With Codex, `/lem init` sets `"codex/gpt-6.3-astra:high"`. |
| `seats.builder` | `lem-builder.md` | The builder, investigator and scout share this seat. |
| `seats.tester` | `lem-tester.md` | Writes the tests. |
| `seats.writer` | `lem-writer.md` | Updates the docs. |
| `seats.merger` | `"claude/opus:high"` | Reviews the pull request. |
| `seats.experts` | `["claude/fable:high", "codex/gpt-6.3-astra:high"]` | One or two available experts check criteria and settle decisions in doubt. |
| `seats.brainstorm` | `"claude/fable:high"` | Runs the [brainstorm](flow.md#the-brainstorm) with `claude` or `codex`. |
| `seats.fallback` | `"claude/opus:high"` | Replaces a failed planner, reviewer, merger, builder, tester, writer, criteria expert or brainstorm unless you set `false`. Each replacement for a plan talk, worker or merge must meet your task’s limits. |

#### Check a seat

| To check | Where to look |
| --- | --- |
| Format | Use `agent/model:effort` with `claude` or [`codex`](codex.md#how-each-job-runs). |
| Agent defaults | You can omit model or effort for the session, merger, builder, tester and writer. |
| Model, effort and source | `lem seat show <task> builder` also takes `session`, `planner`, `tester`, `writer`, `reviewer`, `merger` or `brainstorm`. |
| Default builder, tester and writer | Claude Code uses the file in `.claude/agents/` if present, otherwise Lem’s file. |
| A replacement | [Pull request details](pull-request.md#what-it-says) name both seats and the error. Green stays green. |
| A persona | Its own `seats: ["claude/opus:high"]` line overrides the panel’s seats. |

### `[naps]`

| Key | Default | Use |
| --- | --- | --- |
| `naps.on` | `false` | With `true`, an agent reads recent tasks and leaves a note for the [retro](night.md#the-retro). |

### `[state]`

| Key | Default | Use |
| --- | --- | --- |
| `state.keep_days` | `30` | Days to keep an ended task after its last activity. Use a whole number of `1` or more. |

#### Cleanup of `.lem/state/`

| When | What changes |
| --- | --- |
| One idle hour after cleanup | Lem removes drafts and logs of successful checks. It keeps results, last lines, failure logs and files for `/lem resume`. |
| After `state.keep_days` | Lem deletes the task, its folder, its explainer pages and its lines in `settled.jsonl` and `merge-line.jsonl`. The board and `lem task list --ended` no longer show it. **You cannot resume a dropped task.** Type `/lem` with your request again. |
| While an unfinished step needs the task | Lem keeps the task. Once the step no longer needs it, Lem deletes it at the next hourly check. |
| Before a change | `lem prune --dry-run --days 7` shows what seven days would remove. |

Lem keeps an ended task in these six cases.

- The task belongs to an unfinished feature.
- An unfinished task lists it as a dependency.
- A dropped task depends on it and `/lem resume` can still restart that task from its breaker.
  The resumed task waits for the same tasks.
- An unfinished task waits for it to repair a red base.
- You resumed the task after a drop. The new task or one of its successors is still open.
- Git still lists a worktree for the task, for example one with local changes.

When Lem deletes the task, it also removes any incomplete ticket steps, such as a final comment that failed.
If a removal stops before it ends, you see the whole task or none of it. The next hourly run completes the removal.

### `[jev]`

| Key | Default | Use |
| --- | --- | --- |
| `jev.findings` | `true` | Set `false` to stop [defect and backlog checks](pull-request.md#what-lem-saw-outside-the-task) with Jev here. |

#### What Jev receives

| Check | Data |
| --- | --- |
| Defect | Its location, title and text. |
| Duplicate check | The same plus each backlog item’s title, location and first line. |
| Without `JEV_API_KEY` | Lem sends nothing. |

### `[tracker]`

| Key | Default | Use |
| --- | --- | --- |
| `tracker.kind` | Required in this table | Choose `"linear"` or `"github"` for [tickets](tickets.md), or omit the table. |

## `~/.config/lem/machine.toml`

| Key | Default | Use |
| --- | --- | --- |
| `load.slots` | `1` | Allow this many landings and as many [agent test runs](flow.md#many-tasks-at-once) at once, or `0` for no limit. |
| `serve.port` | `4536` | The local board port. |
| `serve.tailscale` | `false` | Use `lem serve door on` or `lem serve door off` for [access with your Tailscale login](phone.md#set-it-up-one-time). |
| `serve.tailscale_port` | `4537` | The port for Tailscale. |
| `peers.HOST` | None | Set the other Mac’s port with `lem serve join HOST[:PORT]` or remove it with `lem serve leave HOST`. |
| `corrections.collect` | `false` | `true` turns on [the correction queue](night.md#the-correction-queue) for every repository. |

## Lem's files

**In Git**

- `.lem/settings.toml` holds the team’s settings.
- `.lem/profile.md` describes the product.
- `.lem/personas/` contains a file for each person a change affects.
- `.lem/lessons.md` holds your corrections for the agents.
- `docs/rulings.md` holds your decisions. No agent reopens a ruling without asking you.
- `docs/plans/` contains the task plans.
- `docs/backlog/` lists work for later.

You can change the [paths](#paths) for plans and rulings.

**Outside Git, on this computer only**

- `.lem/settings.local.toml` holds your settings for this repository.
- `.lem/worktrees/` contains the task worktrees.
- `.lem/state/` holds tasks, the board and the items you keep.
  Its `review/` folder holds findings and the [repository review](night.md#the-review) messages and pages.

**In `~/.config/lem/`**

- `settings.toml` and `machine.toml` apply to all repositories on this computer.
- `serve.log` records the board server’s output. `lem.log` records faults.
- `scan/` holds the [scan reports and records](scan.md#what-it-writes).
- `review/` holds the [scan review](scan.md#the-review-of-the-scan) messages and pages. They stay when you remove the reports.

## If a step stops

| What you see | What to do |
| --- | --- |
| Wrong file, key or value | Follow the fix in the message. Lem checks all files before it writes a change. |
| `settings-base` | Run the commands in `fix` and try again. |
| [Conflict](merge.md#if-the-merge-stops) in built files alone | Lem deletes and rebuilds those files in the task’s worktree without a question. |
| Setup failed | Check `setup.log` before you try again. |
| A seat failed | If the task waits, type “go on” in its session to retry. |
| A new limit excludes a replacement | Tell the session to retry that role. Lem checks the seat from your settings against the new limit. |
| No brainstorm | Its seat and the fallback cannot start it. [Choose](flow.md#the-brainstorm) to continue the interview or to brainstorm again. |
| Exit `124` | The 30-minute limit for an agent’s test run applies even with `load.slots = 0`. |

### Keys Lem no longer reads

`lem doctor` names `[ask]`, `[auto_pick]`, `[handoff]` (`handoff.tokens`), `branch.explainer` and `load.start`.
You can remove them. For `branch.explainer`, use `lem settings set branch.explainer default --home`
or `lem settings set branch.explainer default --local`.
