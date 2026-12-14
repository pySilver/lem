# The scan across repositories

Type `/lem scan` to find problems that recur across tasks or repositories on this computer.
Use a Claude Code session in agterm with `lem@lem`, in any folder.

## What it reads

The scan uses the board’s list. Run `lem serve add <folder>` to add a repository.
Run `lem serve remove <folder>` to leave one out until the next `lem` command there.

The first scan searches the Claude Code and Codex task transcripts each repository still has.
Later scans start where the last one stopped in each repository.
For a task you started `here`, only the part of your session for that task counts.
The scan skips other sessions and channels. It changes no tracked file, branch or worktree.

## What it writes

Open `~/.config/lem/scan/<day>.md` for the report, even if the scan found nothing.
It names unreadable repositories and gives each finding with its sessions.

A problem in two or more tasks or repositories gets a proposal where its cause belongs.
Look in [**Backlog**](board.md#the-reviewers-items) for proposals that passed. A refuted proposal gets no item.
A problem in one task alone stays in the report.
A scan does not change what the next [retro](night.md#the-retro) reads.

## What leaves this computer

- For a run with proposals, the [Inbox](phone.md#answer-from-the-inbox) gets each proposal and verdict.
  Only proposals that passed name a backlog item.
  The message includes each unreadable repository’s path and the reason.
  Lem reads no notes on a scan attachment. With no proposal, Lem sends nothing.
- A problem in Lem goes to the one clone where you run Lem’s tasks.
  With none or several, the report offers a GitHub issue link.
  **The link sends the finding to GitHub when you open it.**
  Inspect the address for local paths first. Only you submit the issue.

## Schedule a scan

Lem adds no job. To run a scan daily at 03:00, install [cronn](https://cronn.umputun.dev).

```bash
brew install umputun/apps/cronn
```

Copy `agent-session-job.sh` from the cronn skill into `~/.config/cronn/jobs/`.
Add this example under `jobs:` in `~/.config/cronn/crontab.yml`.
Set `JOB_CWD` to a repository that Claude Code trusts and that has `lem@lem`.

```yaml
  - spec: "0 3 * * *"
    command: "JOB_NAME=lem-scan JOB_WORKSPACE=lem-scan JOB_CWD=$HOME/src/shop JOB_PROMPT='/lem scan' $HOME/.config/cronn/jobs/agent-session-job.sh"
    name: "lem: scan"
```

Delete these lines to stop the schedule.

## Remove the reports

Lem keeps the reports and records until you remove them or [uninstall Lem](update.md#remove).
When no scan runs, `rm -r ~/.config/lem/scan` deletes both.
The next scan starts at the oldest task sessions you still have.
