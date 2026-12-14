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
A problem in one task alone stays in the report.
A scan does not change what the next [retro](night.md#the-retro) reads.

## The review of the scan

In [your Inbox](phone.md#answer-from-the-inbox), open the project `~/.config/lem/`.
One thread covers all repositories on this computer.
Each repository with scan proposals that need a verdict gets one reviewer.
A refuted proposal gets no item. Each proposal that passes becomes an open finding.

The scan asks about up to five open findings with the highest harm across all repositories.
Read the repository name in each question. Two repositories can have findings with the same name.

- **Keep** adds one [backlog item](board.md#the-reviewers-items) in that repository. You start the task yourself.
- **Drop** records your decision there. Lem leaves that change out of later reviews.

The [rules for answers](night.md#the-review) apply here too.
When the chosen findings change, a new review replaces the old one. With the same findings, the scan sends nothing.
With no open findings, Lem withdraws the questions.

If a repository becomes unavailable, Lem saves your answer without another question.
Lem applies it when the repository returns to the board’s list and Lem can read it.

## What leaves this computer

- The Inbox gets the questions, the explainer page and the records of runs with proposals.
  Each record lists the repositories, proposals and verdicts. It gives each unreadable repository’s path and the reason.
  If a proposal still needs a verdict, the record goes with a later message.
  The Inbox gets no findings outside these proposals.
  Add notes to your answers. Notes on the file do not reach an item.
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

Lem keeps the reports and records until you remove them.
When no scan runs, `rm -r ~/.config/lem/scan` deletes both.
The next scan starts at the oldest task sessions you still have.
The review stays in `~/.config/lem/review/`. Lem still takes your answers.
[Removal](update.md#remove) with `lem uninstall` deletes all of `~/.config/lem/`.
