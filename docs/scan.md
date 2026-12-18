# The scan across repositories

Type `/lem scan` to find problems that recur across tasks or repositories on this computer.
Use a Claude Code session in agterm with `lem@lem`, in any folder.

## What it reads

The scan uses the board’s list. Run `lem serve add <folder>` to add a repository.
Run `lem serve remove <folder>` to leave one out until the next `lem` command there.

The first scan searches the Claude Code and Codex task transcripts you still have in each repository.
Later scans start where the last one stopped in each repository.
For a task you started `here`, only the part of your session for that task counts.
The scan skips other sessions and channels. It changes no tracked file, branch or worktree.

## What it writes

Open `~/.config/lem/scan/<day>.md` for the report, even if the scan found nothing.
It lists the repositories Lem could not read and the sessions for each finding.

If a problem occurs in two or more tasks or repositories, Lem proposes a fix in the repository responsible for it.
A problem in one task alone stays in the report.
A scan does not change what the next [retro](night.md#the-retro) reads.

## The review of the scan

In [your Inbox](phone.md#answer-from-the-inbox), open the project `~/.config/lem/`.
One thread covers all repositories on this computer.
Lem assigns one reviewer to each repository with proposals that need a verdict.
If the reviewer rejects a proposal, Lem adds no item. Each proposal that passes becomes an open finding.

The scan asks you about up to five open findings that could cause the most harm across all repositories.
Read the repository name in each question. Two repositories can have findings with the same name.

- **Keep** adds one file to `docs/backlog/` in that repository. Look under [**Later**](board.md#backlog).
- **Drop** records your decision there. Lem leaves that change out of later reviews.

The [rules for answers](night.md#the-review) apply here too.
When the chosen findings change, a new review replaces the old one. With the same findings, the scan sends nothing.
With no open findings, Lem withdraws the questions.

A scheduled scan that sends you a review keeps its session open. Answer in the scan’s thread.
That session saves your choices, tells you in the thread what it saved, and does what your reply asks.
A task that you ask for starts in the repository responsible for the problem.
Close the session when you do not need it.
The next scan runs also while that session stays open, and it takes an answer you sent late.

If a repository becomes unavailable, Lem saves your answer without another question.
Lem applies it when the repository returns to the board’s list and Lem can read it.

## What leaves this computer

- The Inbox gets the questions, the explainer page and the records of runs with proposals.
  Each record lists the repositories, proposals and verdicts. It gives each unreadable repository’s path and the reason.
  If a proposal still needs a verdict, the record goes with a later message.
  The Inbox gets no findings outside these proposals.
  Add notes to your answers. Notes on the file do not reach an item.
- A problem in Lem goes to the one clone where you run Lem’s tasks.
  If you have no such clone or more than one, the report gives you a GitHub issue link.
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

If your script does not close the session of its last run, that session stays open until you close it.
The next scan runs all the same.

Delete these lines to stop the schedule.

## Remove the reports

Lem keeps the reports and records until you remove them.
When no scan runs, `rm -r ~/.config/lem/scan` deletes both.
The next scan starts at the oldest task sessions you still have.
The review stays in `~/.config/lem/review/`. Lem still takes your answers.
[Removal](update.md#remove) with `lem uninstall` deletes all of `~/.config/lem/`.
