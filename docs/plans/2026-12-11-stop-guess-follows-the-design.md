# The guess for the stop after the plan follows the design

careful: yes, because the owner called it careful (2026-12-11), and the change reaches two topics: "A change bends a ruling of the owner" (the bullet "The first line is where he corrects Lem's read of a request" changes, by his word of 2026-12-11) and "A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads" (an autonomous task logs the stop as Lem's decision, which the pull request lists).

## Acceptance criteria

Size: full, because the change edits the interview's first questions, a ruling of the owner and two docs pages.

1. When a request sets a data model, an interface or a pattern that later code copies, the interview's stop question gives "Stop after the plan" as Lem's guess, and its `Why:` line names what the request sets: the request "keep each customer's addresses in a table of their own" gets "Stop after the plan for your read, or build? Lem's guess: stop after the plan", with `Why: the request sets a new data model, a table of addresses`.
2. Lem guesses 'stop after the plan' when the request adds product code that later code will copy: a new data model, a new interface, or a first pattern such as a first service layer or a first use of a library; a test, a check, a dev-only script, or a new column in an existing export gets 'build'.
3. Every other request gets the guess "build", but a request that asks for the plan only (for example "plan only: rename the board's Done column") still gets "Stop after the plan", and "rename the board's Done column" gets "build".
4. An autonomous task and a complete request with no interview build as today, also when the request sets a design: a night's task with the request "keep each customer's addresses in a table of their own" logs the stop as Lem's decision "build" and runs to its pull request with no stop at its plan.
5. The owner's ruling and the docs say the new guess: the bullet "The first line is where he corrects Lem's read of a request" in `docs/rulings/rulings.md` says "stop after the plan when the request sets a design, else build" in place of "build by default", with the day 2026-12-11 added, and `docs/flow.md` says the same rule in place of "the guess build, the default".

## How it works

The interview's first page sets the stop's guess from the record and the request. A task that runs without the owner gets no stop question and builds.

```mermaid
flowchart TD
  A["A task on the standard track"] --> R{"Does it run without the owner?"}
  R -->|"yes, an --auto task or a night's"| L["Lem logs the stop as its decision build, and the task builds"]
  R -->|"no"| I{"Does it have an interview?"}
  I -->|"no, a complete request"| N["No stop question: it builds, as today"]
  I -->|"yes"| B{"Did the owner ask for the plan only?"}
  B -->|"yes"| S["Lem's guess: stop after the plan"]
  B -->|"no"| C{"Does the request set a data model, an interface or a pattern that later code copies?"}
  C -->|"yes"| S
  C -->|"no"| D["Lem's guess: build"]
```

## Tasks

1. **The interview and the plan stage set and log the stop as the criteria say.** Serves criteria 1, 2, 3 and 4. Tests after: the change is text for agents, and the tester judges by rule 2 of its rules whether a criterion gets a test. Two pinned cases the plan's new words reach are the tester's to change, since the writer changes no test (`agents/lem-writer.md`) and runs at the same moment as the tester: `tests/unit/guides/test_fewer_commands_docs.py`, `test_criterion_2_the_interview_asks_careful_and_the_stop_first_with_lems_guess`, pins `"Stop after the plan for your read, or build?" has the guess build, the default` in `docs/flow.md`, and takes task 2's exact words in its place, `"Stop after the plan for your read, or build?" has the guess stop after the plan when the request sets a design, else build`; and `tests/unit/owner/test_fewer_commands_texts.py`, whose pins of `interview.md` this task keeps (below), which the tester runs on the branch.
   - `skills/lem/stages/interview.md`, step 2, the paragraph after the sample block ("The stop's guess is ..."): the stop's guess is "Stop after the plan" when the record holds `plan_only`, or when the request sets a design by criterion 2's test (product code that later code will copy: a new data model, a new interface, or a first pattern such as a first service layer or a first use of a library; a test, a check, a dev-only script, or a new column in an export that exists sets none), else "Build". The session reads the ask's words, and the scout's facts when they came before the first ask; the first ask does not wait for the scout (`interview.md`, step 1). The `Why:` line names what the request sets, in criterion 1's form (`Why: the request sets a new data model, a table of addresses`), or, for "Build", that the request sets no design and did not ask for the plan only. The guess's option stands first, as the paragraph's first sentence already says, because `src/lem/model/asks/checks.py` (`choice_faults`, `guess_first`) refuses a page whose recommended option is not first. Keep the sample block as it is (the "Build" case): `tests/unit/owner/test_fewer_commands_texts.py` pins its line and the order of its `Recommended:` lines. Add a short second sample, or a sentence with criterion 1's example, for the stop's guess.
   - `skills/lem/stages/interview.md`, "Without him", step 1: the stop takes "build" whatever the guess of step 2 would be, the one guess an autonomous task does not take, since an autonomous task never stops at its plan (his answer of 2026-12-11, `directions.md`). Keep the phrases `The first two of step 2 are such questions` and `--what "the stop after the plan" --chose "build"`, which the same test file pins.
   - `skills/lem/stages/plan.md`, step 3, where it reads `plan_only`: an autonomous task whose `plan_only` is false and whose `lem decisions list SLUG` holds no decision on "the stop after the plan" (a night's item or another complete request, which has no interview) logs it before the build, `lem decisions log SLUG --by lem --what "the stop after the plan" --chose "build" --why "an autonomous task never stops at its plan"`, so its pull request lists it as Lem's decision, as criterion 4 says. An autonomous task whose `plan_only` is true is one of Lem 0.4.26 that went alone with "go alone, plan only" (`src/lem/model/owner/way.py`, `autonomous`, counts `mode` `alone`; `lem task open` refuses `--plan-only` with `--auto` or `--night`): it logs nothing and keeps its stop at the plan, as `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md` keeps it. A task that runs with the owner and has no interview logs nothing and asks nothing, as today.
2. **The ruling and the docs say the new guess** (the documentation task, the writer's). Serves criterion 5.
   - `docs/rulings/rulings.md`, the bullet "The first line is where he corrects Lem's read of a request": "(build by default)" becomes "(stop after the plan when the request sets a design, else build)", "an autonomous task takes each guess" says that it builds whatever the stop's guess is, and the days end with "2026-12-11". The bullet stays one bullet in the form of `AGENTS.md`, "A ruling that changes a part of another changes that bullet's words".
   - `docs/flow.md`, "The standard track", step 1: the sentence of the stop's guess holds the exact words `"Stop after the plan for your read, or build?" has the guess stop after the plan when the request sets a design, else build`, which the tester's pin of task 1 reads, with what sets a design in plain words (a new data model, a new interface, or a first pattern that later code copies; a new column in an export that exists sets none), and stop when the request said "plan only". The sentence on an autonomous task ("it takes the first two guesses as decisions of Lem's") tells its two paths apart, as the stage texts log them: an autonomous task with an interview (one opened with `--auto` from a request that is not complete) takes the careful guess and builds, and the pull request lists both as decisions of Lem's (`interview.md`, "Without him", step 1); one with no interview (a night's item, or another complete request) asks nothing, its plan makes the careful call (`stages/plan.md`, step 2), and its pull request lists the stop "build" as Lem's decision (task 1's line in `stages/plan.md`, step 3).
   - `docs/when-lem-needs-you.md:23` and `:361`: a plan waits for the owner's read also when he keeps Lem's guess "Stop after the plan" at the interview, not only after "plan only".
   - `docs/index.md:60`: the sample asks for a gift note in an export that exists, which sets no design, so its guess "build" stays true; check it and change nothing when it holds.
   - Any other page of `docs/` that the change makes false. Each changed page follows `AGENTS.md`, "Documentation describes the current state" (ASD-STE100, and a look at the built site at the phone widths 375, 390 and 430, a tablet's and a desktop's).

## Plan talk

Who argued the plan:

- the reviewer: codex, seat `codex/gpt-6.2-sol:high` from `.lem/settings.toml`, status line "GPT 6.2 Sol high"; the one reviewer that sat;
- the defender: claude, status line "Opus 5.5 high". Not the same family.

Seven turns, four questions in the reviewer's list, no question after it. The turns are in `talk-turns.md` in the task directory.

1. **Criterion 3's rename on the fast track: a design choice.** The reviewer: the plain rename "rename the board's Done column" takes the fast track, and when the owner answers "y" at its line (`skills/lem/stages/start.md`, step 4) the builder starts with no stop question, so no build guess is shown, while criterion 3 promises one; the interview's "build" guess answers a question about a plan. The defender: the rename gets "build" on both paths: on "n" the interview's stop question gives "build" (`start.md`, step 4, "n"), and on "y" the fast track's own line "Go? (y / n / careful)" is its build guess, where no plan exists to stop at (`skills/lem/stages/new.md`, "a plan is never on the fast track"). It held twice and goes to step 5 of `stages/plan.md` as a decision in doubt.
2. **The night's stop decision on an old "go alone, plan only" task: a design choice, a layer over the decision "Criterion 4 as approved: a night's task logs the stop".** The reviewer: a task of Lem 0.4.26 with `mode` `alone` and `plan_only` is autonomous (`src/lem/model/owner/way.py`, `autonomous`), so task 1's line would log "build" for a task that keeps its stop. Repaired in b4f45216f: the line runs only when `plan_only` is false. It held: after his build, `src/lem/model/task/build_word.py` (`built`) clears `plan_only`, a fresh lead takes step 3 again, and the line logs "build" with Lem as the actor (`src/lem/app/landing/pr_decisions.py`, `line_of`, `after`) though the owner released the plan. The defender: the layer sits on a cited decision (approved criterion 4), and the input is not realistic here: on the owner's Mac, 5 open tasks have `mode` `alone` and none holds `plan_only` (a scan of each `task.json` in the repositories `lem serve list` names, 2026-12-11; the reviewer's own read agreed). It held twice and goes to step 5 as a decision in doubt.
3. **The pin of `docs/flow.md`: settled.** `tests/unit/guides/test_fewer_commands_docs.py` pins the old sentence, and task 2's edit made it fail. Repaired in e5c9b27c0: task 1 gives the pin to the tester (`agents/lem-writer.md`: the writer changes no test), with task 2's exact words. Settled by the two, not checked by the review.
4. **`docs/flow.md` on the autonomous paths: settled.** The night's task has no interview, so it logs only the stop, not careful. Repaired in 15047b978: task 2 tells an autonomous task with an interview (both logged, `interview.md`, "Without him", step 1) from one with none (the plan's careful call, `stages/plan.md`, step 2, and the stop line of task 1). Settled by the two, not checked by the review.

Mechanisms a repair added: the condition "`plan_only` is false" on task 1's decision line (question 2). It sits on the decision "Criterion 4 as approved: a night's task logs the stop", which rests on the approved criterion 4; the reviewer's word: holds, layer over that decision. Questions 2 and 4 named the same decision.

Raised, not argued: none. Refused as unpriced: none.

What changed in the plan: task 1 got the condition on its `plan.md` line (question 2) and the tester's pin of `docs/flow.md` (question 3); task 2 got the note that the tester's pin reads its exact words (question 3) and the two autonomous paths in `docs/flow.md` (question 4).

## Decisions of the plan

- **Text only, no record field and no code of the app.** The owner's kept guess writes `plan_only` through `lem task read --plan-only`, as today (`src/lem/model/task/read.py`, `stopped`), and the lead stops by that record (`stages/plan.md`, step 3). Rests on Lem's decision 2 in `lem decisions list stop-guess-follows-the-design`.
- **Criterion 4 as approved: a night's task logs the stop.** A night's item is a complete request and has no interview (`skills/lem/stages/new.md`, the path "the standard track from a complete request"), so nothing logs its stop today. The approved text says it logs "build", and the owner's Yes kept that text over the card's proposal 4a. The plan meets it with one decision line in `stages/plan.md`, step 3, which asks nothing and stops nothing. Rests on the approved criterion and the cost: one `lem decisions log` call in an autonomous task.
- **Criterion 3's "rename the board's Done column" gets "build".** In an interview its guess is "build". When such a request takes the fast track, it has no interview and no stop question, and it builds with no stop, which is what "build" means; the criterion's rule holds, and no criterion change is recorded. Rests on `skills/lem/stages/new.md`, the track rule, and on `interview.md`, which the fast track never reaches.
- **The design test reads the request, not the plan.** A request that names a result and no way to it ("customers can have more than one address") may get "build" at the first page, and its lead may still pick a table. Lem's read of that obstacle was O1a, and the owner's Yes kept it: the plan's own careful test (`stages/plan.md`, step 2, the pattern test) still makes such a plan careful, with its talk and the full review. No new stop.
- **The first page does not wait for the scout.** "A first use of a library" is a guess from the owner's words when the scout has not ended; his answer corrects it (Lem's read O6a).

## What this plan does not verify

- How often the new guess is "Stop after the plan" on real requests: no sample of requests was read against the rule. The owner's answer at each first page corrects a wrong guess.
- The stage texts by a run: a change to a stage file has no test, and its test is a real task (`AGENTS.md`, "Checks"). The next task with an interview shows the guess.
