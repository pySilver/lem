# scan

`/lem scan` is Lem's read across repositories: "lem should work per project and I want it also
run a global cross-project (singleton) scan too" (the owner, 2026-12-07). It reads the task
sessions of every repository Lem knows on this Mac, the board's list, and looks for what came back
across sessions and repositories, which the retro of one repository cannot see. Each repository
keeps its own retro (`stages/learn.md`, "retro"). Like the retro, the scan changes no file that git
tracks, whether a scheduled job started it or he typed it, and opens a task only when his reply to
its review asks for one (step 8): what comes back is a proposal in the repository that owns its
cause, a fresh reviewer reads it before he does, and what passes waits as an open finding of
that repository, with no item, for his Keep or Drop in the scan's one review, which lives in Lem's
home folder and asks the open findings of the scan of every repository (step 6), never in the
repository's own review (`stages/learn.md`, retro step 7): only his Keep makes it an item of that
repository's "Backlog". The rest stays in the scan's report in Lem's home folder, with no backlog file. A run
that sent him a review waits for his reply in the review's thread and acts on it (step 8); any
other run ends.

It runs in any folder, a folder outside git too, and reads no project's settings and no lessons
file: its repositories are the list's. One scan runs at a time on the Mac, and its claim holds
while its session's agent runs. A claim whose review waits for his reply runs no scan: the next
`lem scan begin` takes it over in any session, also while its session stays open.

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
   - `filed`: each cause a scan filed that is still open, waiting for the owner's pick in the
     scan's review, or whose item still waits, by its `checkout`, its `name`, its `move` and its
     `item`, null for an open one; and `refuted`: each one the reviewer refuted, with its
     `reason`;
   - `took_over`: the scan whose session had ended, the one this session ran before the owner
     stopped it, or one that waited for his reply to its review, which this run took over, and `finished`: the moments of its runs whose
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
   its `checkout` and `name`) and stays in the report, since that cause waits for the owner's
   pick or its item waits. A finding of a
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
   after that, say its line and go to the owner's Inbox (step 6). Its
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
6. **The owner's Inbox**, after the reviewers' replies or when none started: the scan has one
   review, in one thread of his Inbox filed under Lem's home folder, for the open findings of the
   scan in every repository of the list, and a run sends at most one fresh message there. It
   keeps the rules of a repository's review (`stages/learn.md`, retro step 7), with two words of
   its own: a finding is known by its repository and its name, since two repositories may each
   hold a `scan of 2026-12-14 #1`, and the page and the question name it by its label, `NAME in
   REPOSITORY`, the repository's name being the list's (`scan of 2026-12-14 #1 in shop`); and the
   review has no count. Run `lem scan review`. While his Inbox runs, it first reads his answers
   to the review's questions and writes each in the repository its question names, so its choice
   leaves out each finding he kept or dropped: its result's `picks` give each Keep or Drop it
   saved (the `finding` and its `checkout`, the `pick`, `keep` or `drop`, the `review`'s number, a
   Keep's `item_path`, his `note`), and `not_taken` each answer it saved as not taken, with
   `why`, his words in it; one with `waits: true` waits for its repository, which does not read
   now, and a later read writes it once that repository reads, with no new question. Its
   result's `unread` gives each repository of the list that did not read, with why: no finding of
   it is chosen. Its result's `due` says what the review owes his Inbox, and the run acts on it
   with one `lem scan tell` a message:
   - `nothing`: no message goes. Run `lem scan tell` with no page: it reads the verdicts into the
     report, sends nothing and ends the claim, unless a review of this run left it waiting.
   - `review`: the 5 most harmful open findings of the scan across the repositories, or fewer,
     are not the ones the review he has asks. Its `findings` give each chosen one with its
     `label`, its `name`, its `repository` and `checkout`, harm, why, move, body, source and
     `where`, and `came_back`, the line that names the earlier item when a finding came back,
     else null. The page gives that line too. Make the explainer page of
     those findings with `load-skill` of plannotator-visual-explainer: one page that names each
     finding by its label, and no other finding. Write it as `review/page-N.html` in Lem's home
     folder (`$XDG_CONFIG_HOME/lem` when that is set, else `~/.config/lem`), beside the scan's
     folder and never in it, N being the `number` of the result's `entry`, and leave it there: a
     message that goes again reads its page from that path. Then run `lem scan tell --explainer
     PATH`. The new review replaces the old one in the thread, asks Keep or Drop on each chosen
     finding, and carries the page and the told files.
   - `withdraw`: no finding of the scan is open, and the review he has still asks. Run `lem scan
     tell` with no page: it withdraws the review's open questions.
   - `pending`: a message of an earlier call was written and did not go. Run `lem scan tell` with
     no page: it goes again as it is, under the same key, and its result says `again: true`. But
     when it is a review that asks a finding no longer open, and a message of the review went
     before it, the tell first reads the review thread: a message of it there means the Inbox
     took it, so the tell records it sent and sends nothing, and its result says `again: true`;
     with none, the tell sets it aside and refuses with `review-set-aside`.

   Each tell first reads the reviewers' verdicts into the report. Any message whose attachment
   the Inbox refuses, a told file the owner's reset of the scan's folder removed, goes again at
   once without that file, under a new key, with a `Missing:` line that names it. The tell ends
   the claim, or leaves it waiting for his reply after a review, but keeps it for this run after
   a tell that sends you back to `lem scan review`, to the page or to the tell, since `lem scan
   review` needs the claim:
   - `again: true`, or the refusal `review-set-aside` (no chosen finding is open any more, the
     `pending` review asks one no longer open, or the findings still open are those the review he
     has asks): run `lem scan review` again and act on what it prints. So a `pending` review of
     yesterday goes first, and today's own message goes after it in the same run.
   - `review-left-out`, which names the findings no longer open: make the page again for the
     rest alone, and run the tell again. `review-explainer-names`, which names what the page
     lacks or names too much, and `review-explainer-gone`, a page that does not read: make it
     again as the refusal says, and run the tell again.
   - `review-explainer` (no page while a review is due), `review-not-chosen` (a page with no
     chosen review) and `review-pending` (a page while a message waits to go again): take the
     refusal's fix, which runs `lem scan review` or the tell with no page.

   Its result's `ended` says whether the claim ended, and `waits` whether the claim now waits
   for his reply: true when a message of this run went as `review`, also with `again: true`, and
   no later one went as `withdraw`. After any other end, a fresh review, withdrawal or nothing
   sent ends this step. Once the claim is over, `lem scan review` and `lem scan tell` refuse
   with `not-claimed`; a claim that waits keeps `lem scan review` for his reply (step 8). A
   refusal `told-unsent` says that the Inbox did not take the message, which stays `pending`,
   and the next scan's tell sends it again first; any other refusal names its fix for the
   owner. Say its line in the closing report, and go on.

   Each message carries the told file of each run not told yet that filed a proposal and whose
   proposals all have a verdict, or a repository that does not read with why: the run's record,
   which names each repository, its filed proposals, their verdicts and their items, and no
   finding the run did not file. A run with no proposal has none, and no run sends a message of
   its own. The result's `went` gives the kind of message (`review`, `withdraw` or `nothing`),
   `entry` its number and `url` the thread's link, `asked` the findings it asks by their labels,
   `sent` each run whose told file it carried, with its `file`, and `held` each run whose told
   file waits for a verdict, with why, which a later message carries. After a message went, the
   tell reads his answers once more, which closes the review that message replaced or withdrew:
   its `picks` and `not_taken` give what that read saved, as `lem scan review` gives them.
7. **The closing report**: what the run read (each repository with its `since` and `until`,
   each one `gone` or `unread` with why), each proposal it filed with its repository and its
   move, how many findings stay in the report and the report's path, from each reviewer's
   report each refuted one with its reason and each pass with its harm and why; each answer of
   his that `lem scan review` or `lem scan tell` saved, by its finding and repository, as kept
   with the item's path, dropped, not taken with its `why`, or waiting for its repository; and
   the message that `lem scan tell` sent, with what it asked or carried (the findings by label,
   the withdrawal, the told files), or why none went. When the last tell's `waits` is true, its
   last line says that the session waits for his reply in the review's thread.
8. **The end**, after the tell, or after the refusal of step 1, by the last tell's `waits`.
   - **True**: the claim waits for his reply. Run no `lem session close-job`, and end the turn:
     his reply in the review's thread comes back to this session (`inbox-reply`). On his reply,
     take the steps of a retro that waits (`stages/learn.md`, retro step 9), with `lem scan
     review` in place of `lem proposals review` and the next scan in place of the next retro, and
     with three differences:
     - each answer names its repository, and one may wait for its repository: say so;
     - a refusal `not-claimed` says that a later scan took the claim over and reads his answer:
       say so in the thread;
     - a task he asks for opens in the repository that owns its cause, each command with `lem
       --repo CHECKOUT`.

     A job's script that does not close the session of the run before leaves this one open, and
     the next scan runs all the same.
   - **False, or no tell ran**: `run-in-background` with `lem session close-job`. It closes the
     session once the owner is not looking at it, in any folder. A refusal says that the session
     is the owner's (no job started its agent for this run) or a task's: say its line, and the
     session stays open. Two answers say that there is nothing to close, and the run ends: exit 0
     with `"closed": false`, "the session ID is no longer in agterm's tree", and the refusal "no
     session to close".
