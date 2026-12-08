# One scan across the repositories Lem knows, beside the retro of each

careful: yes, because two of the owner's topics are in reach: "A change bends a ruling of the owner" (task 3 changes his rulings "One Lem for one repository ... no global Lem" and "The read across repositories stays outside Lem", from his words of 2026-12-07), and "Lem writes over something of the developer's: a file in his home or his repository" (task 2 writes into Lem's home folder and files proposals into the state folder of other repositories).

Source: Part 7 of `.claude/reviews/2026-12-07/plan-one-contract.md`, which the owner approved on 2026-12-07 about 14:25 CET, with the limit on what the scan files that he passed with "pass it" (2026-12-07 14:34 CET); the task's `task.md` holds both word for word.

## Acceptance criteria

Size: full, because the change is careful, reaches two rulings and the proposals of every repository on the machine, and a plan never takes the fast track.

1. `/lem scan` reads only the task sessions kept on this Mac for each repository Lem knows here, from where the last scan of that repository stopped, or from the oldest kept session if no scan ran yet; a second scan while one runs names the session that runs it and writes nothing, and the scan after a dead one takes it over and says so.
   1. The board lists `lem` and `mybaze`. The last scan read `lem` up to 2026-12-07 03:00 UTC, and no scan read `mybaze` yet.
   2. At 2026-12-08 03:00 UTC, `/lem scan` starts. It reads the transcripts of the task sessions of `lem` changed since 2026-12-07 03:00 UTC, and those of `mybaze` that its state folder keeps.
   3. A second `/lem scan` at 03:05 says that a scan runs since 03:00 and in which session, and writes nothing.
   4. A repository on the list whose folder is gone is not read, and the report names it.
   5. The session of a scan closes at 03:10 before its end. The next `/lem scan` starts, and says that it took over the scan of 03:00.
2. A finding seen in two or more sessions, or in two or more repositories, becomes one proposal for its cause, filed in a folder that git ignores in the repository that owns the cause, on the owner's Mac only; a finding seen in one session of one repository stays in the report and makes no file.
   1. The scan finds that a builder ran the checks from the main checkout in the task `gift-note` of `lem` and in the task `refund-total` of `mybaze`, and the cause is a rule of `mybaze`.
   2. It files one proposal in `mybaze`, which names both tasks; `lem` gets none for it.
   3. It finds a slow test in one session of the task `export-order` of `lem`, and nowhere else.
   4. That finding is in the report only, and no repository gets a backlog file for it.
3. When the cause of a finding is in Lem itself, the scan files it as a proposal in a copy of Lem's source only when you run Lem's tasks in that copy on this Mac; otherwise the finding stays in the report, which gives the address where you send it to the Lem project.
4. An automatic check reads the proposals of each repository and turns down the weak ones with a reason the report keeps; the rest become backlog items in the owner's local folder, and only the owner gets one message that lists each repository and its proposals.
5. Each run writes its report to one file under a folder that the docs name by its full path (`~/.config/lem/scan/`), and the report says what the run read and, for each finding, its repositories, its sessions, and whether the scan filed it and as which proposal; a run with no finding writes a report too.
6. A scan does not change where the repository's own regular review of past sessions starts next, and that review does not file a second proposal for a cause the scan already filed.
7. The owner's rulings say, in his words, that this scan is Lem's one read across repositories, and that it files only what comes back.
8. The docs say which repositories `/lem scan` reads and how a repository gets on that list or comes off it. They also say that it reads only the sessions Lem opened for tasks, which files it writes into each repository (git ignores them) and where the report is. Last, they say that it runs only when you start it, and they give the cronn lines to schedule it, to install cronn and to remove the job.

## How it works

The flow of one run, from its start to the owner's Inbox.

```mermaid
flowchart TD
  A["/lem scan starts in a session"] --> B{"Does a scan already run on this Mac?"}
  B -->|"yes"| C["It says since when and in which session, and writes nothing"]
  B -->|"no"| D["It takes the scan's claim in Lem's home folder"]
  D --> E["It reads each repository's task sessions since that repository's last scan"]
  E --> F{"Does the finding come back in 2 sessions or 2 repositories?"}
  F -->|"no"| G["The finding goes in the report only"]
  F -->|"yes"| H["One proposal for the cause, in the repository that owns it"]
  H --> I["That repository's reviewer reads it: refuted, or an item of the Backlog"]
  I --> J["One Inbox message for the scan, with each repository and its proposals"]
  G --> K["The report in Lem's home folder, and the claim ends"]
  J --> K
```

## Tasks

1. **Proposals of the kind `scan`.** Criteria 4 and 6. A day's record of a scan's proposals is `scans/DAY.json` in the state folder of the repository that receives them, named `scan of DATE #N`, beside `night/` and `retros/`. `lem proposals add --kind scan`, `list`, `verdict` and `drop` take it as they take the retro's. `lem proposals tell` of a repository leaves the scan's records alone: the scan sends them in its one message (task 2), so no record of a scan reaches the owner twice. `newest.retro.at` of `lem proposals list` reads only `retros/`, so a scan does not move a retro's start. `lem proposals list` gives the scan's proposals with the others, and `skills/lem/prompts/proposals.md` (task 3) refutes a later retro's proposal whose cause an item of a scan already holds, as it does today for an item of the retro. The two-release rule: Lem 0.4.26 (`BEFORE` in `src/lem/model/task/release.py`) reads no `scans/` folder, and a test reads an item that a scan's verdict wrote with the reader of the backlog that 0.4.26 has (the board's `read()` in `src/lem/board/views/backlog/read.py`). Files: `src/lem/addons/proposals/record.py` (`Kind`), `days.py` (`FOLDERS`), `names.py`, `listing.py`, `telling.py` and `told_*.py` as the kind reaches them, `src/lem/cli/proposals/add.py`; tests beside `tests/unit/addons/flow/test_proposals.py` and `test_proposals_told.py`.
2. **The command `lem scan`.** Criteria 1, 2, 3, 4 and 5. A noun `scan` with three verbs, in the layers of `[tool.importlinter]`, and in `UNLISTED` of `src/lem/cli/listing.py`, so that it notes no repository of its own. Each refuses a session that does not hold the claim, but for `begin`:
   - `lem scan begin` takes the claim: under the lock `scan.lock` of the home folder (`kernel/locks.py`), it writes `scan/claim.json` with the session's agterm id and the time, and refuses with the code `running`, since when and the session, while a claim stands whose session is still in agterm's tree; a claim whose session left the tree is taken over, and its result says so. It prints, for each checkout of `~/.config/lem/workspaces.json` (`board/workspaces.py`, `listed`), its name, its `since` (the newest scan run that read it, from the home folder's `scan/` records, or null and then the oldest session its state folder keeps), and the transcripts of its task sessions changed since then (the `transcript` of each line of `.lem/state/tasks/SLUG/sessions.jsonl`, as the retro reads them), with each task's slug; and each checkout that is gone.
   - `lem scan end --file -` takes the run's findings: what it read, and each finding with its cause, its move, its body, its `where`, the repository that owns the cause (a checkout of the list, or `lem`), and its sessions (repository, task, transcript). The code applies the count of criterion 2 to each finding and files only one that comes back (the numbers are a first guess, as the owner passed them), as one proposal of the kind `scan` in that repository (task 1). A finding for `lem` goes to the checkout of the list whose `.claude-plugin/plugin.json` names the plugin `lem`, or, with none, stays in the report with that reason and a link that opens a new issue on Lem's project with the finding's text filled in (the project's address from the plugin's own manifest); the scan opens nothing itself. It writes the day's record `scan/DAY.json` (the runs, the `since` and `until` of each repository, each finding with its proposal's name or why it was not filed) and the report `scan/DAY.md` for a person, whose first lines say what a proposal is (a file in a folder of that repository that git ignores) and that nothing left the Mac. A second run of a day adds its part under its own time. A run with no finding writes both too. A takeover reads from each repository's last ended run, so the dead run filed nothing twice: its proposals exist only when its `end` ran, and then `tell` of the next run sends them.
   - `lem scan tell` runs after the reviewer of each repository: it reads the verdicts of the scan's proposals in each repository, writes each refused one with its reason and each item into the report, sends the owner one Inbox message for the run (each repository with its proposals, the report attached), through the same Plannotator port as `lem proposals tell`, and ends the claim. A record of an earlier scan whose message did not go goes in this one. With no proposal, it sends nothing and ends the claim.
   Files: new `src/lem/cli/scan/`, `src/lem/app/scan/` (or the layer the contracts allow), `src/lem/records/` for the claim and the day's record, `src/lem/cli/nouns.py`, `src/lem/cli/listing.py`; tests in a new `tests/unit/scan/`.
3. **The stage and the rulings.** Criteria 1 to 7 as texts. A new stage file `skills/lem/stages/scan.md`, read only when `/lem scan` runs, as the retro's part of `learn.md` is: since when (`lem scan begin`), what it reads (narrow searches of each transcript, never a whole read, and a hit counts only when its record's `timestamp` is since that repository's `since`), what it looks for (what came back across sessions and repositories: a correction given again, a step that failed the same way, a review finding that repeats), `lem scan end`, the reviewer of `skills/lem/prompts/proposals.md` once for each repository that got a proposal (its `checkout:` line), `lem scan tell`, and `lem session close-job`. The row `scan` in the table of `skills/lem/SKILL.md` and the word in its description. `skills/lem/prompts/proposals.md` names `scan of DATE #N` beside the night's and the retro's, and refutes a proposal whose cause an item of another kind holds. `skills/lem/stages/learn.md`: the retro's `lem proposals tell` step says that a scan's records go in the scan's own message. `docs/rulings/rulings.md`: the bullet "One Lem for one repository" and the retro's bullet change, in his words, for this scan alone; the limit he passed goes into the scan's bullet, with its numbers as the session's form. A line for `scan.md` in `tests/unit/texts/word_limits.toml`, and a text test beside `tests/unit/texts/test_retro_texts.py`. The skill's texts name no project.
4. **The docs.** Criterion 8, and each document the change makes false. `docs/night.md`: a part on the scan across repositories (which repositories and sessions it reads, the files it writes into each repository and in `~/.config/lem/scan/`, that it runs only when the owner starts it, the cronn line that installs cronn, the job he adds on his yes and how he removes it, as the night and the retro have; that a repository is on the list once a Lem command ran in it on this Mac, and the command or the file edit that takes it off; that it reads only the sessions Lem opened for tasks and changes no branch or worktree; how long the files of `~/.config/lem/scan/` stay and how to remove the folder; the agents a run starts, one reviewer for each repository with proposals, and that its time is not measured); `docs/index.md` and any page that says Lem reads one repository only (search for "one repository", "across repositories", "global"); `lem help` texts of the new noun say "the owner". `docs/rulings/history.md` only if a line there names the changed rulings.

## Decisions

- **`/lem scan` is a subcommand of its own, with one stage file.** The owner asked for a scan beside the retro of each project, and the retro reads one repository; a word of its own keeps `/lem retro` as it is. A scheduled job types it, so he learns no command for it. Undo: a word of another name.
- **The scan adds no scheduled job.** His ruling: "a scheduled job is still added only on his yes", and auto mode refuses the install of a scheduler. The docs give the cronn line; the guess of Part 7 (a scheduled job) is his to add.
- **The claim ends by its session.** A claim stands while its agterm session is in agterm's tree, since `/lem` runs inside agterm only; a scan whose session died leaves no claim that blocks the next one. A time limit was the other option, and it guesses how long a scan takes.
- **The code, not the agent, applies the limit.** `lem scan end` counts the sessions and repositories of each finding and files only what comes back, so that the owner's limit holds whatever the agent writes, and a test shows it.
- **One repository receives each proposal: the one that owns the cause.** A finding names it; Lem's own text goes to Lem's checkout on the list, found by its plugin manifest. Lem files nothing outside this machine: with no checkout of Lem, the report gives the address of Lem's issues, and the owner files one if he wants.
- **A scan reads task transcripts only.** The owner's words from each channel are read by the retro of each repository; the scan looks for what repeats across sessions and repositories. Undo: a later task adds `lem corrections said` to the scan.
- **The first scan of a repository reads all that its state folder keeps**, as the first retro does.

## What it will not verify

- A scheduled run: the task adds no job, so the first scheduled scan is his.
- The quality of the findings on the real transcripts of this Mac: the tests use made-up transcripts and repositories.
