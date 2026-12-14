# The scan across repositories

A [retro](night.md#the-retro) reads one repository. `/lem scan` reads the task sessions of all the
repositories that Lem knows on this computer. It looks for a problem that came back: in two or
more tasks, or in two or more repositories. Type `/lem scan` in a Claude Code session in agterm
that has the plugin `lem@lem`. It runs from any folder.

## What it reads

- **The repositories of the board**, in `~/.config/lem/workspaces.json`. A `lem` command in a
  repository where Lem is set up adds it to this list, and `lem serve add <folder>` adds one.
  `lem serve remove <folder>` removes one, until the next `lem` command in it. The scan reads no
  repository whose folder is gone, and its report names it.
- **Only the sessions of tasks.** The folder of each task, `.lem/state/tasks/<task>/`, lists the
  transcripts of its sessions, of Claude Code or of Codex. When the shape of a task ran `here`,
  in your own session, the scan reads that session only from the open of the task until the
  task left it. The scan reads no other session, and none of your words from other channels. In a transcript, it only
  searches for some words.
- **From where the last scan of that repository stopped.** The first scan of a repository reads
  all the task sessions that its `.lem/state/` keeps.

The scan changes no file that git tracks, no branch and no worktree.

## What it writes

A finding that came back becomes one **proposal**, in the repository that owns its cause. A
finding of one task in one repository stays in the report only, and writes no file in a
repository. In each repository, the scan writes only in `.lem/state/`, which git ignores:

- `.lem/state/scans/<day>.json`: the proposals of the day's scans, each named
  `scan of <day> #<n>`.
- `.lem/state/backlog/`: the items of the reviewer, as for the retro.

A cause in Lem itself goes to the one clone of Lem where you run the tasks of Lem on this
computer. With no such clone, or with two or more, the finding stays in the report. The report
gives a link that opens a new issue on the project of Lem, and the scan does not open it.

The scan keeps its own files in `~/.config/lem/scan/`:

- `<day>.md`: the report of the day, for you. Each run adds what it read, and each finding with
  its repositories, its sessions and its proposal, or why it has none. A run with no finding
  also writes it.
- `<day>.json`: the record of the day. The next scan of each repository starts from it.
- `claim.json` and `scan.lock`: the one scan that runs on this computer.
- `told/<run>.md` and `told/<run>.json`: the file of a run that
  [the review of the scan](#the-review-of-the-scan) attaches, and the record of that message.

The review of the scan keeps its files in `~/.config/lem/review/`: `sent.json`, each message of
the review, and `page-<n>.html`, the page of each review. `~/.config/lem/proposals.lock` is their
lock.

Lem does not remove these files. When no scan runs, `rm -r ~/.config/lem/scan` removes the
folder of the scan. Then the next scan reads each repository again from its oldest kept session.
This command keeps the review of the scan, and Lem still reads your answers to its questions.
`lem uninstall` removes all of `~/.config/lem/`.

## A run

1. The scan takes the claim. While another scan runs, it names that session and the start time,
   and writes nothing. When the session of a scan closed before its end, the next scan takes
   over and says so. When you stop a scan and type `/lem scan` again in its session, the scan
   starts again. It says that it took over the scan it stopped.
2. It reads the task sessions, and writes the report and the proposals.
3. For each repository with a proposal of a scan that has no verdict, one reviewer agent reads
   the proposals, as [after a retro](night.md#the-retro). A refuted proposal becomes an item.
   A proposal that passes becomes an open finding, with no item. The review of the repository
   does not ask a finding of the scan.
4. The scan reads your answers, and then sends one message or none to
   [the review of the scan](#the-review-of-the-scan).

A run starts the agent of its session and one reviewer for each such repository. Lem has no
measurement of how long a run takes.

The retro of a repository files no second proposal for a cause that a scan filed. A scan does
not change where the next retro starts.

## The review of the scan

The scan has one review for all the repositories, in one thread of
[your Inbox](phone.md#answer-from-the-inbox). Its project in the Inbox is `~/.config/lem/`, and
not a repository. It has the rules of [the review of a repository](night.md#the-review):

- It asks Keep or Drop on the open findings of the scan with the highest harm, 5 or fewer, from
  all the repositories.
- Each question names its finding and the repository, for example
  `scan of 2026-12-14 #1 in shop`. Two repositories can each have a finding with that name.
- When the findings to ask change, a new review replaces the old review. When they do not
  change, no message goes. When no finding of the scan is open, Lem withdraws the questions.
- A message attaches a page that explains the findings. It also attaches the file of each run
  that filed a proposal: each repository, its proposals, their verdicts and the item of each
  refuted proposal. A repository that the scan cannot read is in the file with the reason. A
  run waits for a later message until all its proposals have a verdict.

Your answer writes in the repository of its finding:

- **Keep**: Lem writes one item on the [**Backlog**](board.md#the-reviewers-items) of that
  repository, and none in another repository.
- **Drop**: Lem writes your no in the record of that repository.
- When Lem cannot read that repository, for example because its folder is gone, Lem keeps your
  answer. It writes the answer when the repository is on the list again. Lem does not ask that
  question again.

The board server reads your answers at each look at your Inbox. The scan also reads them before
it chooses the findings to ask, and after it sends a message.

## What leaves this computer

- The messages of the review of the scan. They hold the findings that the review asks, the
  filed proposals with their verdicts, the path of each repository that the scan cannot read
  with the reason, and no other finding. A note on the file of a run does not go to the item.
- The text of a finding, in the address of an issue link, when you open the link. The link
  holds the text as the agent of the scan wrote it, and not the paths of the sessions. The agent
  must not write a path of your computer in it, but no code checks this. Read the text before
  you send the issue.

## When it runs

The scan runs only when you type `/lem scan`, or when a job of [cronn](https://cronn.umputun.dev)
types it. Lem adds no such job. This line installs cronn, and its guide tells how its agent
starts at login:

```bash
brew install umputun/apps/cronn
```

To add the job, copy the job template `agent-session-job.sh` of the cronn skill into
`~/.config/cronn/jobs/`. Then add these lines under `jobs:` in `~/.config/cronn/crontab.yml`.
Set `JOB_CWD` to a repository where you installed the plugin `lem@lem`, and which Claude Code
trusts. This job starts at 03:00 each day:

```yaml
  - spec: "0 3 * * *"
    command: "JOB_NAME=lem-scan JOB_WORKSPACE=lem-scan JOB_CWD=$HOME/src/shop JOB_PROMPT='/lem scan' $HOME/.config/cronn/jobs/agent-session-job.sh"
    name: "lem: scan"
```

The session of the job closes itself at its end. cronn reads `crontab.yml` again in 10 seconds.
To remove the job, delete its lines from `crontab.yml`. `lem uninstall` names each cronn job of
Lem.

## Back to Lem 0.4.27

Lem 0.4.27 shows an item of a scan's proposals on the board, but it cannot drop it. With that
release, remove such an item by hand: delete its file from `.lem/state/backlog/`.
