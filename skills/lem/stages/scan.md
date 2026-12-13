# scan

`/lem scan` is Lem's read across repositories: "lem should work per project and I want it also
run a global cross-project (singleton) scan too" (the owner, 2026-12-07). It reads the task
sessions of every repository Lem knows on this Mac, the board's list, and looks for what came back
across sessions and repositories, which the retro of one repository cannot see. Each repository
keeps its own retro (`stages/learn.md`, "retro"). Like the retro, the scan changes no file that git
tracks, opens no task and asks the owner nothing, whether a scheduled job started it or he typed
it: what comes back is a proposal in the repository that owns its cause, a fresh reviewer reads it
before he does, and what passes waits as an open finding of that repository, with no item, which
the repository's review does not ask (`stages/learn.md`, retro step 7). The rest stays in
the scan's report in Lem's home folder, with no backlog file.

It runs in any folder, a folder outside git too, and reads no project's settings and no lessons
file: its repositories are the list's. One scan runs at a time on the Mac, and its claim holds
while its session's agent runs.

1. **Since when.** `lem scan begin` is the first command, with nothing before it. It takes the
   scan's claim and prints what this run reads:
   - `checkouts`: each repository it reads, with its `name` and `path`, its `since` (where the
     last scan of it stopped; null for its first scan, which reads all that its state folder
     keeps), `until` (this run's moment), its `transcripts` (each `path`, its `task` and its
     `claude` id, the transcripts of its task sessions changed since `since`; the transcript of
     the owner's own session that shaped a task `here` holds his own work before and after the
     shape, so it comes once for each task it shaped, with its own `since`, the shape's start,
     and its own `until`, the shape's end, which it leaves out while the shape runs) and its
     `undecided` proposals of the kind `scan`, of any run, which wait for a reviewer;
   - `gone`: each repository of the list it cannot read, with `why` (its folder is gone, its
     state folder does not read);
   - `held`: the findings of earlier runs that filed nothing, each with its `name` (`scan
     2026-12-07 #3`), its `cause`, its `sessions`, and `refuted`, the refuted cause it named
     with its new fact, or null;
   - `filed`: each cause a scan filed whose item still waits, by its `checkout`, its `name`, its
     `move` and its `item`; and `refuted`: each one the reviewer refuted, with its `reason`;
   - `took_over`: the scan whose session had ended, or the one this session ran before the
     owner stopped it, which this run took over, and `finished`: the moments of its runs whose
     filings this `begin` made first. Say that it took that scan over.

   A refusal `running` says since when a scan runs and in which session: this run writes
   nothing. Say its line, and go to the end (step 8). Any other refusal names its fix: say its
   line, and go to the end.
2. **What it reads**: each transcript that `begin` printed, and nothing else of the sessions.
   Narrow searches only, for the words of a correction, a step's name, an error's words, a
   review's finding or a task's slug, never a whole read, and a hit counts only when its
   record's `timestamp` is at or after its repository's `since` (any, when it is null) and before
   `until`, and, in a transcript with its own `since`, also at or after that `since` and before
   its own `until` (any, when it has none). To name a cause's place, read the file that owns the step in that repository: its
   rule file, its `AGENTS.md`, its lessons file; write none. A repository you could not read
   whole (a transcript that does not open, a search that failed) goes into `unread` with why:
   it keeps its `since`, and the next scan reads it again.
3. **What it looks for**: what came back, across sessions and across repositories. Each finding
   is one cause, with every session that shows it, in whichever repository: one proposal for one
   cause, never one for each repository.
   - a correction the owner gave again, in another session or another repository;
   - a step that failed the same way in two tasks: the same refusal, the same error, the
     same wrong command;
   - a review finding that repeats across tasks;
   - a held finding that a session of this run shows again: name it in `same_as`, so that its
     sessions count with this run's.

   A finding names the repository that owns its cause, as `owner`: a `path` of `checkouts`, or
   `lem` when the cause is in Lem's own text or app. It names the cause in one line, the move in
   one line, the `body` (the file, the change and the case), the `where` (the file it would
   change, `PATH` or `PATH:SYMBOL`), and each of its sessions of this run, as a `checkout` and a
   `transcript` that `begin` printed. A finding owned by `lem` names each file by its path in
   Lem's source, and no path of this computer: its text can go into an issue link. A finding of
   a cause in `filed` names that cause (`filed`,
   its `checkout` and `name`) and stays in the report, since its item waits. A finding of a
   cause in `refuted` names it too, with `new_fact`, the fact the reviewer's reason did not
   know, only when there is one: without one it stays in the report. A finding that names a
   held finding with `refuted` takes that cause and its fact when it gives none of its own.
   Write a finding that only one task shows too: it stays in the report, where a later run can
   name it as held.
4. **End the run**, also when it found nothing, on stdin as a quoted heredoc:

   ```bash
   lem scan end --file - <<'JSON'
   {"read": "4 transcripts of gift-note and 2 of refund-total, since each repository's last scan", "unread": [], "findings": [
     {"cause": "a builder runs the checks from the main checkout", "area": "rules", "move": "A builder runs each check in its worktree", "body": "the file, the change, and the case in each session", "where": ".claude/rules/testing.md", "owner": "/path/of/the/checkout", "sessions": [{"checkout": "/path/of/the/checkout", "transcript": "/path/of/a/transcript/begin/printed.jsonl"}], "same_as": ["scan 2026-12-07 #3"]}
   ]}
   JSON
   ```

   `read` says what the run read, and `findings` holds each finding of step 3. `unread` holds
   each repository not read whole, as `{"checkout": PATH, "why": WHY}`. `area` is lower-case
   words joined by hyphens; `same_as`, `filed` and `new_fact` are left out when they name
   nothing. The code, not you, applies the
   limit: it counts the sessions of each finding, the distinct pairs of a checkout and a
   transcript of its own and of each held finding it names, and files the finding only when it
   comes back, in two tasks or more or in two repositories or more (the owner's limit,
   2026-12-07, its numbers a first guess; counted by task, since a task has several sessions).
   It files it as one proposal of the kind `scan` in the repository that owns its cause. A cause
   in Lem goes to the one checkout of the list that holds Lem's source and runs Lem's tasks; with
   none, or with two or more, it stays in the report with a link that opens an issue on Lem's
   project, which only the owner opens. A refusal names the
   finding and what `begin` did not print: correct the JSON and call it again, twice at most;
   after that, say its line and go to the owner's Inbox (step 6), which ends the claim. Its
   result gives the day's `report` and `record` in Lem's home folder, `filed` (each `checkout`,
   with the `names` of the proposals filed there, `scan of 2026-12-08 #1`) and `kept` (the
   findings that stay in the report).
5. **The reviewer, for each repository** with an undecided proposal of the kind `scan`: one in
   `undecided` of `begin`, of an earlier run, or in `filed` of `end`, of this one. For each such
   `checkout`, `spawn-builder` with the brief

   ```
   Read `skills/lem/prompts/proposals.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
   checkout: the checkout's path, as begin printed it
   ```

   Each judges every proposal of its repository with no verdict, the night's and the retro's
   too, and writes its verdicts through `lem proposals verdict` into that repository's state
   folder; the reviewers of two repositories may run at the same time. Wait for each reply,
   which is its report. With no such proposal, no reviewer starts.
6. **The owner's Inbox**, after the reviewers' replies or when none started: run `lem scan
   tell`. It reads the verdicts into the report, and sends each run whose proposals all have a
   verdict, or a repository that does not read with why, as one message, with a file attached that names each repository, its filed
   proposals, their verdicts and their items, and no finding the run did not file. A run with no
   proposal sends nothing. Then it ends the claim. Its result's `sent` gives each run's file and
   its thread's link, and `held` each run that waits for a verdict, with why, which the next
   scan sends. A refusal names each file the Inbox did not take, after the claim ended: the next
   scan's `tell` sends it again as it is; say its line in the closing report, and go on.
7. **The closing report**: what the run read (each repository with its `since` and `until`,
   each one `gone` or `unread` with why), each proposal it filed with its repository and its
   move, how many findings stay in the report and the report's path, from each reviewer's
   report each refuted one with its reason and each pass with its harm and why, and each
   message that `lem scan tell` sent or why none went.
8. **The end.** `run-in-background` with `lem session close-job`, after the tell, or after the
   refusal of step 1. It closes the session once the owner is not looking at it, in any folder.
   A refusal says that the session is the owner's (no job started its agent for this run) or a
   task's: say its line, and the session stays open. Two answers say that there is nothing to
   close, and the run ends: exit 0 with `"closed": false`, "the session ID is no longer in
   agterm's tree", and the refusal "no session to close".
