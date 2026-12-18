# A scheduled retro or scan waits for the owner's reply

careful: no. The change reaches no topic of `flow.topics`: it touches no task's record, no landing,
no push and no settings, and the one owner's choice it meets (where a task he asks for in his reply
is shaped) is logged as the lead's decision with its reason, so the pull request lists it.

## Acceptance criteria

Size: full, because the retro's and the scan's ends change in their stage texts, and the scan's tell keeps its claim after a review, a change of code.

1. A scheduled retro that sent the owner a Keep/Drop review stays open, and on his reply in the review's thread it saves his picks, says in that thread what it saved, and does what his words there ask: the retro of 08:19 sends five findings; at 09:57 he answers "Keep 1, Drop 2" with "Start Lem task on one that prevented nightly release"; the same session writes finding 1 as an item of `docs/backlog/`, records his no to finding 2, says both in the thread, and opens that task.
   1. The retro's tell went as `review`: the session runs no `lem session close-job`, and waits.
   2. His reply comes back to the session: it runs `lem proposals review`, which saves his picks.
   3. It replies in the review's thread with each Keep and its item's path, each Drop, and each answer it could not take with its reason.
   4. It does what his other words in that reply ask.
   - no test: a change of stage text (skills/lem/stages/learn.md, step 9) that reaches no topic; its `answers` only read the picks that review/sent.json already holds, and a real scheduled retro holds the text.
2. A scheduled scan that sent the owner a Keep/Drop review stays open with its claim, and on his reply its `lem scan review` saves his picks with no `not-claimed` refusal, says in the thread what it saved, and does what his words there ask: the scan of 07:00 sends three findings; at 09:30 he answers "Keep 1"; the same session saves it and says so in the thread.
   - no test: loud: without the waiting claim, `lem scan review` in the waiting session refuses with not-claimed; its `answers` reach no topic.
3. A scheduled retro or scan that asked the owner nothing closes its session as today: a retro whose tell went as `count` or `withdraw`, or sent nothing (`nothing`, or the refusal `told-unsent`), and a scan whose tell went as `withdraw` or `nothing`, each run `lem session close-job`.
   - no test: a change of stage text that reaches no topic; a run that asked nothing takes today's close.
4. A session that waits sends no new review after his picks: when `lem proposals review` or `lem scan review` says a new review is due (the next five findings), it waits for the next scheduled run, which sends it.
   - no test: a change of stage text (skills/lem/stages/learn.md step 9, skills/lem/stages/scan.md step 8) that reaches no topic; its test is a real scheduled retro or scan.
5. A scan session whose review he never answers does not stop the next scan: the scan of Monday 07:00 sends a review and waits; he does not answer; at Tuesday 07:00 the job closes Monday's session, and Tuesday's scan starts, takes the claim Monday's session held, and reads any answer he gave late.
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_review_read_by_release.py` in `tests/contract/test_review_read_by_release.py`
6. No text of `skills/lem/commands.md`, `skills/lem/stages/init.md`, `skills/lem/harness/claude-code.md`, `skills/lem/harness/claude-code/task-session.md`, `docs/night.md` or `docs/scan.md` still says that every retro or scan session closes itself at its end.
   - no test: a change of text that reaches no topic; the review reads it.

## How it works

```mermaid
flowchart TD
  A["The retro or scan sends its message"] --> B{"Does it ask Keep or Drop?"}
  B -->|"no"| C["The session closes, as today"]
  B -->|"yes"| D["The session stays open, the scan keeps its claim"]
  D --> E{"Does he answer before the next run?"}
  E -->|"yes"| F["It saves his picks, says so in the thread, does what he asks"]
  E -->|"no"| G["The next run closes it, takes the claim and reads his answers"]
```

The scan's claim gets a third state. Today a claim either runs a scan or is gone. After this
change a claim whose review went **waits**: its session may still be open, but it runs no scan.

```mermaid
stateDiagram-v2
  state "No claim" as N
  state "A scan runs" as R
  state "Waits for the owner's reply" as W
  N --> R: "lem scan begin"
  R --> W: "the tell sent a review"
  R --> N: "the tell withdrew, or sent nothing"
  W --> W: "his reply: lem scan review saves his picks"
  W --> R: "the next lem scan begin takes it, in any session"
```

## How it holds the load

At most one scheduled retro and one scheduled scan a day wait at a time. A waiting session holds
no lock and runs nothing: it is an idle pane. A waiting scan claim stops no other scan, since the
next `lem scan begin` takes it over at once, also while its session stays open (a setup whose job
script does not close the session of the run before, as the cronn skill's template). So a scan
whose review nobody answers costs one idle pane until he or the next run closes it, and no scan.

## The plan's decisions

1. **A waiting scan claim is marked in the claim, and the next begin takes it in any session.**
   `Claim` gets one new key, `waits` (the moment the review went, null while a scan runs). `lem
   scan tell` writes it when its message went as `review`, in place of the end of the claim; a
   tell that went as `withdraw`, or as `nothing` with no earlier mark, ends the claim as today.
   `lem scan begin` takes over a claim with `waits` even while its session stands, and names it in
   `took_over` as it does a dead one. Rests on: the grilling's obstacle at
   `src/lem/addons/scan/standing.py:25-36` (a claim stands while an agent sits in its pane) and at
   `docs/scan.md:59-71` (the cronn template closes no session of the run before), both read in the
   code: without the mark, criterion 5 fails on every machine but the owner's, and his own typed
   `/lem scan` is refused `running` while a scan waits. The old release reads the new claim, since
   records read unknown keys past (`src/lem/records/base.py`), and its own begin refuses
   `running` while the waiting session stands, as it would for any scan that runs.
2. **The review commands say every saved answer of the review he answers, whoever saved it.** The
   board server's look saves his picks too (`src/lem/addons/inbox/picks.py` for a repository,
   `src/lem/addons/inbox/home_picks.py` for the scan), so when the waiting session wakes,
   `lem proposals review` or `lem scan review` often saves nothing and its `picks` is empty. Both
   results get one new key, `answers`: each saved answer of the current review (Keep or Drop with
   the item's path, or not taken with why), in the form of `picks` and `not_taken`. The session's
   reply in the thread is built from it. Rests on: the grilling's obstacle at
   `src/lem/addons/proposals/review_picks.py:225-258`, read in the code.
3. **A session waits when a message of its run went as `review` and no later one of the run went
   as `withdraw`.** Not "the last tell's `went`": a `pending` review of yesterday may go again with
   `again: true`, and then today's tell goes as `count` or `nothing`, while the review still asks
   (the grilling's obstacle at `src/lem/addons/proposals/review_due.py:116-124`). For the scan the
   tell's result says it in one key, `waits`.
4. **A task that his reply asks for opens in a new session, with no line of the open.** The open's
   line ("here or new?", `stages/new.md`, step 2) is a terminal line, and he answered from his
   Inbox: he would not see it. A shape run `here` would sit in the job's session, which the job's
   next run closes (the grilling's obstacle at `src/lem/app/sessions/closing_job.py:53-54`). So the
   open takes the path of a session where `lem session place` says `asks: false`: a new session.
   The reply in the thread names the task, its first line and that its shape waits in its own
   session. Logged as the lead's decision.
5. **The waiting session ends the same way as before only when he closes it or the job closes it.**
   It closes nothing itself after his reply: the job's next run, or he, closes it. A second reply
   of his in the same thread is taken the same way.

## Tasks

1. **The scan's waiting claim and the review's answers** (criteria 2, 4, 5 and the third step of
   criterion 1). Tests after: the shape of the claim decides where the compatibility case goes.
   - `src/lem/records/scan_claim.py`: the key `waits: Moment | None = None` and the docstring.
   - `src/lem/addons/scan/telling.py`: `told_runs` keeps the claim with `waits` set when the
     message went as `review` (also with `again: true`), keeps a claim that waits when a later
     tell goes as `nothing`, and ends it after `withdraw` or a `nothing` with no mark, as today
     for the refusals outside `KEEPS`; the result (`Telling` in `sending.py`) gets `waits: bool`.
   - `src/lem/addons/scan/beginning.py`: `taken_over` takes a claim with `waits` from any session.
   - `src/lem/addons/scan/home_due.py` and `src/lem/addons/proposals/review_picks.py` (or the
     command modules that print their results): the key `answers`, each saved answer of the
     current review, for `lem scan review` and `lem proposals review`.
   - `src/lem/cli/scan/tell.py`: its `--help` says that a review keeps the claim, waiting for the
     owner's reply, and that the next begin takes it.
   - The case: `tests/contract/test_review_read_by_release.py`, the test of the release before that
     reads the scan's home folder: after a review the claim is there with `waits`, and the release
     before reads it (`claims.read` of the old code), where today it asserts that no claim is left.
2. **The stage texts of the retro and the scan** (criteria 1, 2, 3, 4, 5 and the skill texts of
   criterion 6). A builder.
   - `skills/lem/stages/learn.md`, "retro": the opening paragraph and step 9, by decisions 3 to 5.
     Step 9 splits in two. A run with a review that still asks (decision 3): run no `lem session
     close-job`, and end the turn. On his reply in the review's thread: `lem proposals review`; a
     reply in that thread (`inbox-reply`) with its `answers` (each Keep with its item's path, each
     Drop, each answer not taken with its `why`); then what his other words there ask, a task by
     decision 4; a `due` of `review`, `count` or `withdraw` waits for the next retro, and no tell
     runs. Every other run: `lem session close-job` as today. The draft of the fast track,
     `fast-track-draft.diff` in the task directory, is a start; its step 9 reads the last tell
     only, which decision 3 corrects.
   - `skills/lem/stages/scan.md`, step 6's paragraph on `ended` and step 8: the same for the scan,
     with the tell's `waits`; a `lem scan review` refused `not-claimed` in a waiting session means
     that the next scan took the claim and reads his answer: the reply in the thread says so.
   - `skills/lem/stages/new.md`, step 2: the open of a task that a waiting retro or scan starts on
     his reply runs no `lem session place` and asks nothing, as for `--auto` and the night.
   - `skills/lem/commands.md` (the rows of `learn`, `retro` and `scan`), `skills/lem/stages/init.md`
     section 7, `skills/lem/harness/claude-code.md` (`run-in-background`, the close-job line) and
     `skills/lem/harness/claude-code/task-session.md` (the close-job line): no sentence that every
     retro or scan session closes itself.
3. **The documentation** (criterion 6, the docs). The writer.
   - `docs/night.md` and `docs/scan.md`: no sentence that every retro or scan session closes
     itself; and one plain sentence of what a developer sees now: a retro or a scan that sent a
     review to the Inbox keeps its session open until the developer answers, closes it, or the
     job's next run closes it. `docs/scan.md:59-71` (the job script to copy) says that a script
     that does not close the session of the run before leaves that session open, and that the next
     scan still runs.

## The tests

Only criterion 5 reaches a rule of this repository's `AGENTS.md`: the claim's new key is a change
of a record's form, so the release before must read it (the two-release rule). Its test is the case
of task 1. Every other criterion changes stage text, or keeps a loud refusal: its line at the end of
the build says `- no test: REASON`.

## What it does not verify

- That his reply in the review's thread wakes the job's session. It is Plannotator's routing: a
  send from a session carries that session's tag (`src/lem/app/asks/inbox.py`, the
  `PLANNOTATOR_SESSION_TAG` line), as every question of a task's session does, but no real reply
  to a job's session is tried in this task. The first scheduled retro after the merge shows it.
- The owner's own job script at `~/.config/cronn/jobs/agent-session-job.sh`: it is his, outside the
  repository.
