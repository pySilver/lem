# The fast track's first read starts with the checks

careful: yes, because the change moves the review's read of a fast-track change into the time the checks run, and a read that a red check or a moved branch made false could make a pull request say green when it should not, or let a change land that the checks or the review did not pass.

## Acceptance criteria

Size: full, because the fast track's landing gets a new command, the two briefs after the checks change, and three stage texts and one guide follow.

1. On the fast track, an agent that did not build the change starts reading it when the checks of its tip start, and once those checks pass, the review only judges each test of the criteria against what that run printed.
   1. Task fix-footer-typo is on the fast track, and its builder moved it to ready at tip a1b2c3.
   2. The landing starts. The checks of a1b2c3 on base 7d8e9f wait for a place, then run for 3 minutes.
   3. While they wait or run, the early read reads the diff of a1b2c3 against 7d8e9f, decides how much review the change needs, replays each criterion's line that says another test catches its break, and writes its findings.
   4. The checks pass. The review reads what each test of the criteria printed in that run, takes the early read's findings, and writes the review's record.
   5. The board's activity shows that the early read began before the checks ended.
2. On the fast track, a builder drafts the pull request's page while the checks run, and the page says green or not green only from Lem's lines written after the review.
   1. While the checks of a1b2c3 run, a builder drafts the page's story of the change, its list of files and its pictures.
   2. After the review, a builder finishes the page from that draft with the verdict, the checks, each criterion with its proof, each decision and what is open, as Lem's lines give them.
   3. The page says "Green." only when Lem's lines say green; no line of the draft stands in for a line of the verdict or the checks.
3. When a check fails, the fix starts at once with no wait for the early read or the draft, and nothing those two produced reaches a pull request, also when the checks of the same commit run again and pass.
   1. The checks of a1b2c3 fail because the machine lacks a tool.
   2. The owner installs the tool, and the checks of a1b2c3 run again and pass.
   3. The second run brings its own early read and draft. The review and the page take those, never the ones of the failed run.
4. An early read and a draft count only for the commit and the base of the run of the checks they began with: when either moved, they are dropped.
   1. The early read and the draft are made for a1b2c3 on base 7d8e9f.
   2. A repair moves the tip to d4e5f6, and the checks of d4e5f6 run with their own early read and draft.
   3. The review and the page of d4e5f6 take only those of d4e5f6; nothing made for a1b2c3 reaches its pull request.
5. The early read's own answer is never taken as a review's record: `lem land read SLUG --record` refuses it, also for a task whose criterion has no test, so each pull request rests on a review written after its checks passed.
6. Every guard of the landing stays as it is: the review's record cannot be written before the checks pass, a repair still gets a new review, and the merge agent reads each proposed pull request, as today. The early read takes no step of the landing and holds none of its locks.
7. On the standard track nothing changes: Lem refuses the early read for its task in one line that names the track and says that nothing is wrong, and the landing runs the polish pass, then the checks, then the review, as today.

## How it works

The fast track's landing after this change, from the builder's ready to the merge agent's read.

```mermaid
flowchart TD
  A["The builder moves the task to ready"] --> B["The landing starts, takes the base, and the checks of the tip begin"]
  B --> C["An early read reads the diff of the tip"]
  B --> D["A builder drafts the page"]
  B --> E{"Did the checks pass?"}
  E -->|"no"| F["The repair starts at once, and the early work counts for nothing"]
  E -->|"yes"| G{"Is the early read of this run of the checks?"}
  G -->|"yes"| H["The review judges the proof and takes the early read"]
  G -->|"no"| I["The review reads the whole change, as today"]
  H --> J["A builder finishes the page from the draft"]
  I --> J
  J --> K["The pull request, then the merge agent's fresh read"]
```

## Tasks

1. **The early read's command, `lem land early SLUG`** (criteria 1, 2, 6, 7). Tests first: each rule takes facts and gives a refusal or a brief, so a red test tells the builder what to make. The checks' step of a task on the fast track, once its refusals before the gate passed (`src/lem/app/landing/checks_step.py:act`, after `checks_take.ready`) and before it waits at the gate, sends the task's live session the line `lem: SLUG early` (`src/lem/app/sessions/waking.py`; a wake that opens no session, as `waking.stays` gives for the Inbox's: with no live session it sends nothing, and the review reads the whole change, as today), whatever command started the run. On that line the session runs `lem land early SLUG`, which waits for nothing: while the checks' step of the worktree's tip holds the task's lock with its run id, it publishes two briefs in the task directory, each naming that run of the checks by its id (the `run` of the checks' step lock, `src/lem/store/steps.py:Holder.run`, a fresh uuid for each run), the tip and the base it runs on: the early read's (the inputs of the review's brief, `src/lem/app/landing/review_brief.py`, with no proof, the attempt and the floor of the review that is due after a pass, the run's folder `early/RUN/`, and the path of the early read's answer in it) and the early page's (the request, the criteria, the report, the range, and the path of the draft under `explainer-draft/`). Its `next` starts both agents. It takes no step lock, writes no landing step, and uses up no attempt of the review. It refuses a task on the standard track in one line that names the track and says that nothing is wrong, a task whose checks' step holds no lock now (the newest end's outcome in its why: the run ended before the session took the line), and a landing whose due step is past the checks. It marks the start of each early agent in a span form that the release before reads (the two-release rule). Files: a new module beside `src/lem/app/landing/review.py`, its rules in `src/lem/model/landing/`, the command line in the landing's Click group, the line in `src/lem/app/landing/checks_step.py` and the why `early` in `src/lem/app/sessions/waking.py`, and `src/lem/model/task/span_forms.py` only when a span needs a new job.
2. **The briefs after the checks take the early work only for its own tip and base** (criteria 3, 4, 5). Tests first: the rule that voids an early read is a function of the record and the world. `lem land read` publishes `early` in its brief: the path of the early read's answer when its run id is the `run` of the passed run on record, with its tip and base, else null. It is null as well unless four things hold: the review that is due is a review of the change (no read of a resolution, and no short read of a later run, `src/lem/model/landing/review.py:short`, which reads no diff); its attempt is the one the early brief named, so that the early work serves one attempt only and a silent attempt moves it on (`src/lem/model/landing/review_cover.py:gone_on` counts each); its floor is no higher than the early brief's (the owner's careful word during the checks raises it, `src/lem/model/landing/review_due.py:floor`); and the early answer has a source in `answered`. The checks' step writes that id into its record, `run` of `Checked` (`src/lem/records/landing/checks.py`), a new key beside the others that the release before reads past; its test reads a `Checked` of the old form, with no `run`, and finds no early work for it; a red run, a run stopped or refused, and a run again on the same tip each void the early work of the run before. `lem land explainer` names the early draft in the builder's paths by the same rule, else none. `lem land read SLUG --record` refuses the early read's answer itself (its form or its path marks it as early), also when the proof on record is empty: `src/lem/model/landing/green_proof.py` passes an answer for an empty proof, so that check alone does not hold criterion 5. Files: `src/lem/app/landing/review_brief.py`, `src/lem/app/landing/explainer_inputs.py` or the module that writes the builder's paths, and their models; `src/lem/records/landing/checks.py` and `src/lem/app/landing/checks_step.py` for `Checked.run`.
3. **The stage texts of the fast track's landing** (criteria 1 to 7). No test: a stage text's test is a real task. `skills/lem/stages/land.md`: on the fast track, on the line `lem: SLUG early`, run `lem land early SLUG` and start both agents as its `next` says (`skills/lem/prompts/session.md`, "A wake-up", names the line), wait for the early read's reply before `lem land read` when the checks passed, and on a red end take the repair at once with no wait. `skills/lem/prompts/review.md`: the early read (steps 1 to 6, and every part of step 7 that reads no output of the checks: the bar, the judgment of each `- no test: REASON` line against the topics and the compatibility rule, the replay of each `- no test: caught by` line, and the level, the repeat and the reach of each test the diff adds, with its `out_of_reach`; no proof, no record, its answer file) and the read that takes it (check its run, tip and range against the brief, take its careful call, route, findings, bar, `no test` verdicts, replays and tests' levels, judge each entry of the proof from the run's `printed` and `branch_printed`, the one part of step 7 left to it, and write the record; with an empty proof it judges nothing and writes the record from the early answer). The early read works only in its run's folder, `early/RUN/` in the task directory, RUN being the run id: a clone of the worktree at the tip, made and set up once as step 7's copy is today, where it reads the diff, where the review tool's round reads and writes its output, and where each `caught by` line is replayed (the clone reset to the tip between lines); it reads and runs nothing in the worktree, where the checks run and, after a red, the repair builder works, and it removes its clone before its reply, as step 7 removes its copy today. An early read of a red run runs on to its end in its own folder, and nothing waits for it or stops it: the next run's early read has another folder. The test changes of the diff are the early read's: criterion 1 has the review after the checks only judge each test of the criteria against what that run printed. `skills/lem/prompts/landing-explainer.md`: the draft and the page finished from it. `skills/lem/prompts/session.md`, "A wake-up": the line `lem: SLUG early`.
4. **Documentation**: `docs/flow.md`, "The fast track", step 4, says that the checks run, then an agent reads the change; after this change the read starts with the checks. The writer corrects that step and any other sentence of `docs/` that the change makes false.

## Decisions

- The early read and the read after the checks are two agents that meet through a file of the task directory, not one agent that waits: a file survives a session's hand-over and a compaction, and the harness contract has no capability to continue an agent. It costs one short agent more than today's one read; the read after the checks reads no diff when the early read counts.
- No command waits beside the checks for them to begin: the checks' step itself sends the session the line `lem: SLUG early` once its refusals passed, so that a run stopped at `base` (a conflict) or refused before its gate sends nothing, nothing is left waiting to attach to a later run, and each run of a fast task brings its early work whatever command started it. `lem land early` publishes only while that run holds the lock, so that the tip and the base it reads are the ones the checks run on: the `base` step's rebase comes before. The early work belongs to that one run of the checks: a red, stopped or refused run voids it, also when the same tip runs again (an owner's repair of the machine, `skills/lem/stages/land-repair.md`), since the run again brings its own.
- The early read does the replay of each `- no test: caught by` line (`skills/lem/prompts/review.md`, step 7): it needs no output of the checks, and it is a run of its own that would otherwise wait after them.
- `lem land read --record` refuses the early answer by its own mark, not by the proof's check, which passes any answer when the proof on record is empty (the experts' pick C, decision 3).
- The early work is the fast track's only: the ask names the fast track, and the standard track's polish pass changes the tip after the first checks.
- One new key in the task's record: `run` of `Checked`, the id that the checks' step lock already gives each run (`src/lem/store/steps.py:step`), written beside the other keys, which the release before reads past (`src/lem/records/base.py:Frozen` forbids no unknown field). A run's start time is no id: the lock's `since` comes before `Checked.at`, and a moment drops the fraction of a second (`src/lem/kernel/clock.py:now`). The briefs carry the early work, and the spans show its time. A span that needs a new job keeps a form the release before reads.

## What it will not verify

- The time a real fast task saves: Astra's 15.1 to 9.2 minutes is an unmeasured estimate, and the first fast tasks after the merge measure it.
- That an agent follows the new stage texts: the first fast task after the merge shows it.
