# plan

The lead's first stage. A plan here is short and written by the task's lead, which then gives
each of its code tasks to a fresh builder, their tests to the tester and its documentation task to
the writer (`stages/build.md`). It exists so the builder has thought before typing and so a
reviewer can tell what was meant; it is not argued line by line before the build. Only a careful
or large plan is talked through, by its defender and not by you (step 4).

Before the plan, look at the other tasks (`lem task list`). When the code you read shows that
this task builds on what another task changes and that task has not ended (it is not landed,
answered or dropped; its plan names the function, the table or the file this task needs, and the
base does not have it yet), write no plan. Move back to the queue, and record the dependency:

```bash
lem --repo WORKTREE task move SLUG queued --line "WHAT THIS TASK NEEDS FROM THE OTHER, IN ONE LINE"
lem --repo WORKTREE task read SLUG --type TYPE --why "WHY" --track full --then lead --after OTHER-SLUG
```

Take `TYPE`, `WHY` and each `--careful` topic from `shape` in `lem task show SLUG`; the read keeps
who wrote the request. Keep any other dependencies and the owner's `--order`. End the lead's span
with `lem task span SLUG lead end`, then write `report.md` as `stages/build.md` gives it and
`handoff.md`, and close this session as step 7 of "The request" (`stages/request.md`) says. A
dropped task is no task to queue behind again: what a task started past a dropped task still needs
of it, its plan builds inside it. Two tasks that only touch the same file each go on: when the first
one merges, the later pull request is brought onto the base if the forge calls it conflicting.

An order that the owner gave stays, even if the task does not need the result. Read `order` and
`after` in `lem task show SLUG`, and the words in the ask of `task.md` that put the whole task
after another task ("After gift-note-in-export: ...", "when the gift note task lands"). For a
dropped dependency of an autonomous task, follow step 7 of "The request" (`stages/request.md`).
The owner's `lem task start` command clears `order` and `after` and writes `the owner's word` in the
task's journal (`stages/start.md`, "His word to build"). Read that record before the ask, so his
words in `task.md` do not bring back an order he removed. A task that started all the same while the
task he named has not landed or been answered gets no plan and no code: queue it as above, with his
words as the first line, the words of his that give the order on one line,

```bash
lem --repo WORKTREE task move SLUG queued --line "the owner's order: After gift-note-in-export"
lem --repo WORKTREE task read SLUG --type TYPE --why "WHY" --track full --then lead --after gift-note-in-export --order "After gift-note-in-export"
```

and name his words in your report. When you see no need for his order, add a line to the block.
Say why and that "start SLUG now" starts the task. Activity and the timeline show the line.
For a task queued already, write the whole block again with that line. Say the same in your
report. A task he named that ended has met his order. Go on.

1. **Write the plan** as one file at the path `lem --repo WORKTREE task plan-file SLUG`
   prints (`path`; its name is the settings' `paths.plan_file`, `YYYY-MM-DD-<slug>.md` unless they
   say otherwise). Step 2 commits and records it. After a bug, the investigator's test, when it
   committed one, comes before it. It opens with the acceptance criteria, the owner's document: he reads them and not
   the rest of the plan. Each takes a test or a `- no test: REASON` line by rule 2 of "The rules
   of a test" in the tester's file. Read `SKILL_DIR/prompts/writing.md` before you write it; the
   plan and your report take its forms.
   - `## Acceptance criteria`, in the form `lem criteria show --help` shows.
     First run `lem criteria approved SLUG`. When the owner approved criteria at his interview,
     they are your criteria: copy the section word for word, numbered the same, and add only the
     test lines under each, at the end of the build. For a refactor, name the behavior to keep.
     Apply rule 2 to the change. A break of the new code needs that code first, so mark that
     check "tests after". Its builder, as every builder, runs only the
     tests of the files it changes and of their direct callers. You may break a criterion's text
     into other lines; you may not change a word of it. The plan follows the task's
     `directions.md` too, when the task directory has one. When its line `The approved mockup:`
     names a version (`mockup-N.html`), each task that changes what a person sees names its
     path and follows it with his directions at his yes to the criteria. His choices override
     the mockup. A choice he withdrew binds nobody. Leave the preview controls and **Copy choices**
     out of the product. A criterion or a direction the code shows you cannot keep, or a
     criterion that is missing, is a decision of
     the build
     (`stages/build.md`, "A choice in the build") with its own record (`lem decisions criterion`),
     never a silent edit: `show`, `record` and `red` refuse a plan whose criteria are not the
     approved ones with each recorded change, word for word, or whose `Size:` is not the approved
     one. Criteria approved for the fast track do not reach a lead: a task that needs the standard
     track after all comes to you with his approval of its criteria for that track;
   - with no approved criteria, read `SKILL_DIR/stages/plan-criteria.md` and follow it before
     you record the criteria;
   - with criteria in groups that you wrote into `criteria.md` in the task directory: after the
     approval (his yes, `--read` or `--alone` of `stages/plan-criteria.md`), with no "One pull
     request" of his on record and no `plan_only` (step 2), commit no plan: remove the plan file
     you began, and run "The split" of `stages/feature.md` with `criteria.md`, whose tick puts
     Lem's comment of the parts on a ticket;
   - run `lem criteria record SLUG`: it refuses a section that does not have the form, or that
     departs from the approved criteria, and it puts the criteria where the board and Lem's status
     show them;
   - when the change builds a flow, a rule with branches or a state that moves, one chart of it
     under `## How it works`, after the criteria, below the sentence it shows, or a criterion's own
     chart directly under it;
   - `## How it holds the load`, when `load` in `lem criteria approved SLUG` gives numbers: a
     short paragraph of how the plan holds them at that size. The load stays in his approval:
     `lem criteria record` refuses a plan with a `## The load` part;
   - `## Rules and their places`, only when the change adds or changes a rule the code must
     follow, a rule two tasks share among them: each rule in one sentence, in bold; the search
     that found its places, by three spellings and one layer up or down (its callers, its
     readers); each place by `path` and symbol, with the task that owns it;
   - `## Tasks`: a numbered list of one to seven tasks, or more only as step 2 says, each an
     outcome a reviewer can check alone and one builder can finish in a context of its own, with
     the criteria it serves and the files it expects to touch. Point to the case that proves the
     outcome. Leave local steps to the builder; the places of a rule are not local, and its task
     owns each one the part above lists. Cite the caller, permission or event order behind each
     shared rule or irreversible step. You give the count of the numbered lines under that
     heading to `lem task planned` (below): a plan of more than three is large, gets a plan talk
     before any code (step 4) and a review round at the least, and a count under one is refused
     there. Mark each code task
     "tests first" for an acceptance case. Reserve "tests after" for checks outside the
     agreed set that need the code's shape. Give the reason in one line. The tester starts by these
     marks, at most twice whatever the count of tasks, and once more for a repair of the
     proof on the base before the test is protected (`stages/build-repair.md`);
   - the documentation task, last, when the change makes a document false: a guide, the README,
     the agent document, the rules in `.claude/rules`, a page of help. Write it like any other
     task, with the documents it corrects by path and what in each one the change makes false; it
     serves no criterion unless a criterion is about a document, and it carries no mark of the
     tests. The writer takes it, never a builder. The landing's polish pass checks that no
     document the change made false was missed; it is the check, not the place where documents
     are written;
   - the decisions the plan takes, each with the answer it assumes and what the answer rests on;
   - what it will not verify, and why;
   - `## The bar`, only when the change has to lower it (a comment that tells a checker to skip a
     line, a skipped or deleted test, a weaker assertion): one line for each such file,
     `- PATH: REASON`; the tester adds one for each file of the cases it removes, `- PATH: N tests
     removed, REASON`, and a case that the rules of a test give no place is a reason that holds.
     The review finds each lowered
     bar in the diff and judges its reason: when it holds, the pull request stays green; when it
     does not, or no reason is given, it is not green and the owner reads that line himself. So
     lower it only where the mark is right.
   Before writing, read the rule files that cover the files the plan touches and the project's
   lessons (`lem path lessons`). `lem rules FILE ...` prints those rule files, the ones with no
   scope of their own too: do not match a file's `paths:` by eye.
   When the branch already holds a plan (a builder that stopped at the plan), do not write
   another: read it against the code as it is now, and fix what the code has outgrown before the
   commit in step 2. The end of a feature is the exception: the plan of the whole on
   `feature/SLUG` is the parts' map, and the end writes its own (`stages/feature.md`, "The end").
2. **Is the task careful?** Two tests, and one yes is enough:
   - *a topic*: the project's topics (`flow.topics` in `lem --repo WORKTREE settings show`), each
     a sentence of the owner's about what must never go wrong here. Read the plan against each
     one: does a task change how that thing behaves, or could a defect in a task reach it? No
     code matches a topic, and no file name settles it: a price is computed in more places than
     `billing/`. This is your judgment, and a person can overlook a danger that you see in the
     code, so say what you see. In doubt, yes.
   - *a pattern*: the plan starts product code that other code will copy (a first service
     layer, a first use of a library in the product). A test, a check or a tool of the
     developer's is no such pattern: a new kind of test makes no plan careful.
   Read `owner_careful` with `lem task show SLUG`. A date there is a yes too, whatever the two
   tests give: the owner called the task careful before its plan, in the ask or later.
   Write the call into the plan as one line under its title, before `## Acceptance criteria` (a
   line that is no criterion is refused inside that section), `careful: yes` or `careful: no`,
   with the one sentence of why: the topic in the owner's words and the task that reaches it, the
   pattern, or what you checked to say that none is reached. The landing reads the call from the
   task's plan record, and a yes stays a yes: a later commit that writes `no` does not take back
   the talk or the full review. Put the reason in the report. The agent that reviews the diff
   before the pull request reads the change against the same topics, and a careful call of its
   own makes the request careful whatever the plan said.
   A plan that needs more than seven tasks becomes parts that you make before its commit, with no
   new question to him ("The lead's split" of `stages/feature.md`), when the split can run: his
   approved criteria hold two or more outcomes that two parts can hold, the task is no part, and
   his "One pull request" is not on record (`lem decisions list SLUG`, `directions.md`). When it
   cannot (one criterion that needs every task, a part of a feature, or his "One pull
   request"), `## Tasks` holds every task the plan needs, past seven. Log why in one line, which
   the first lines of the pull request show, `lem decisions log SLUG --by lead --what "the
   split" --chose "one pull request" --why "WHY"`, and say it in the report; after his "One pull
   request" his own decision is that line, and you log none. A task whose record holds
   `plan_only`, with criteria in groups or a plan past seven tasks that the split can take,
   splits at his Build and not before: its plan is one plan of the whole, whose `## Tasks` names
   each part with its criteria, one task for each part (step 3).

   Commit the plan with its careful call and its task list. Then record it before the talk or
   the build:

   ```bash
   lem --repo WORKTREE task planned SLUG --tasks N [--careful "WHY"] [--large]
   ```

   `N` is the count under `## Tasks`. Give `--careful` with the plan's reason when it says yes,
   and `--large` when the count is more than three. This writes `plan` and moves the task to
   `planned`. When you resume and `lem task show SLUG` already has `plan`, keep that record: the
   count and careful call are the ones the plan took to its talk or build. When the commit exists
   but `plan` is absent, record the committed plan's count and call before going on.
3. **A careful or large plan is talked through before a builder leads its build.** When the
   `plan` record says careful or large, read `talk` in `lem --repo WORKTREE task show SLUG`: the
   counts `lem task talked` wrote for its plan talk, when present.
   - *absent*: the talk of step 4 comes first.
   - *a record*: the talk is done, and you lead the build of the plan it left: skip step 4, take
     the questions it left open at step 5, and go on. Read the `## Plan talk` section first: a
     repair changed the plan after you wrote it.
   Read `plan_only` in `lem --repo WORKTREE task show SLUG` here, after the commit and not at the
   start: the record alone says whether you stop at the plan. A `planned` with a line other than
   `the owner reads the plan` (step 2's, the plan talk's end, a landing's `needs a session`) is
   no stop, and the rest of this step holds for it. An autonomous task whose `plan_only` is false
   and whose `lem --repo WORKTREE decisions list SLUG` holds no decision on "the stop after the
   plan" (a night's item or another complete request, which had no interview) logs it before the
   build, `lem --repo WORKTREE decisions log SLUG --by lem --what "the stop after the plan" --chose "build" --why "an autonomous task never stops at its plan"`;
   it asks nothing and stops nothing. One whose `plan_only` is true went alone with the plan only
   on Lem 0.4.26, since `lem task open` now refuses `--plan-only` with `--auto` or a night: it
   logs nothing and keeps its stop. A task that runs with the owner and had no interview logs
   nothing here.
   When `plan_only` is true, take the plan's decisions through step 5 first, then run `lem
   --repo WORKTREE task plan-waits SLUG --summary FILE`, with no explainer page (his ruling of
   2026-12-11: "No explainer for plan then"), FILE your summary of the plan (what it builds, its
   number of tasks, whether it gets the full review, a chart where it branches), which tells the
   parts he is likeliest to change first (the data model, an interface, what a user sees) and the
   mechanical tasks last. Its first paragraph is the case in plain words, what the plan builds, in
   prose with no heading, chart, table or fold. The task stays `planned`, held for the owner with
   the line `the owner reads the plan`. The plan to read has one place, the task's thread in his
   Inbox: the server's message there opens with your summary's first paragraph, then Build and
   Drop, then the rest of your summary, the plan attached. The command's `say` is your one line:
   the plan that waits, the thread's link, and that he may type his answer here; say it, and ask
   nothing more. When he asks for a page of the plan, make it with `load-skill` of
   plannotator-visual-explainer and keep it with `lem --repo WORKTREE task explainer SLUG --kind
   plan --page HTML --markdown MD`, which shows it on the board's Explainers card. The wait takes
   no page later, and its message stays as it went. Typed here, he gets the page's path in one
   line; replied in the thread, answer there (`inbox-reply`) with the page's file of the task
   directory attached, and the link that command printed as `tailnet` only when it printed one,
   never its local `board` link, which his phone does not open.
   Then wait in this session for his build or his "drop", replied in the thread
   (`inbox-reply`) or typed here, the one exception: his build ("build it", or a bare "yes" or
   "go") takes "His word to build" of `stages/start.md`, his drop `/lem drop SLUG`; each ends the
   wait. For a plan of the whole (step 2), his build runs the split in the place of the build:
   after `lem task build SLUG`, "The split" of `stages/feature.md` with his grouped criteria, or
   "The lead's split" with the groups of the plan's parts, and the fix of its refusal takes the
   plan's commits onto `feature/SLUG`. No part stops at a plan of its own.
4. **A careful or large plan gets a plan talk before any code**, in a pair you open under this
   session: its agent, the plan's defender (`prompts/defender.md`), holds the talk with the
   reviewer in its other pane by `stages/talk.md`, over a list of questions that closes with the
   reviewer's first turn, and writes its record into the plan as `## Plan talk` and into the
   task's record with `lem task talked`. You do not read that file.
   1. Write `report.md` with why the plan is talked through (the topic, the pattern, the owner's
      word, or the count), and `talk-brief.md` in the task directory, with this and nothing more:

      ```
      Read `skills/lem/prompts/defender.md` in the folder that `lem version` prints as `root`, and follow it; when `lem version` fails, stop and say that `lem` is not on the PATH, with `lem doctor` as the check.
      task: SLUG
      branch: the task's branch
      worktree: the worktree's absolute path
      task directory: the task directory's absolute path
      Limits: only the limits in force on the agents the defender starts, the reviewer's stand-in too
      ```

   2. Move to `building` with `lem --repo WORKTREE task move SLUG building --line "the plan talk runs"`.
      End the lead's span with `lem task span SLUG lead end`, then mark the pair's lead with
      `lem task span SLUG lead start --by session`. Keep that span if the pair opens again.
      Bring `Limits:` in `talk-brief.md` up to date from Constraints before each open
      and as soon as a limit changes while the pair runs, even during the wait below.
      Remove the line when none apply. Keep the private reason in the task's session.
      Open the pair (`open-task-session`, the plan talk's) with that file, on the seat that
      `lem --repo WORKTREE seat show SLUG planner` prints. A pair whose agent gives an error at its
      open is a seat that failed. The harness file says how its stand-in opens, or the block of
      step 3 comes.
   3. `run-in-background` with `lem session wait SLUG --until planned,held,blocked --companion ID --quiet TASK_DIR/talk-turns.md`,
      `ID` the pair's id from its open and `TASK_DIR` the task directory, where the defender keeps
      the talk's turns as they come. At a breaker the defender writes `handoff.md` while
      you wait. While the reviewer's agent waits at a prompt that only the owner answers, the
      defender holds the task for his step: that hold ends no wait that names `blocked`, no
      `quiet` comes while it stands, and the 45 minutes count again from its lift. Its row in
      "Waits for you" is his one notice: write no line about it. When the wait ends:
      - `planned` with `the plan talk is done`: close the pair (`open-task-session`), end its lead
        span, and start `lem task span SLUG lead start --by builder`. Go on at step 3, which now
        finds the record.
      - The `hold` is `held`: the defender tripped the breaker. Close the pair, read the
        defender's handoff and take up the breaker as `stages/breaker.md` says under "After it".
      - The `hold` is `blocked`: close the pair, then read the block's line, `hold_line` of
        `lem --repo WORKTREE task show SLUG`. A line that opens with "the page of the breaker's
        stop cannot be made" is the defender's breaker with its page skill missing, and names no
        seat: take "A block of the breaker's page" of `prompts/session.md`, "What comes next",
        and never `lem seat again`. Any other block is a seat of the talk that gave an error,
        with no fallback to stand in for it: mark this session as waiting for the owner
        (`mark-waiting`), then say the block's first line in one line, with that it waits in the
        task's thread of his Inbox and that he may type his answer here, the last text of your
        turn, and wait. On his "go on", run `lem --repo WORKTREE seat again SLUG`, which writes
        `building` again and names the seat it tries again, and open the pair at step 2 once
        more: its defender goes on from `talk-turns.md`.
      - `"companion"`: the pair is gone and no state came. Read `talk` in
        `lem --repo WORKTREE task show SLUG` and the plan's `## Plan talk` first. A record there
        means the talk ended and its defender stopped before its state: go on as on `planned`. No
        record: open the pair once more at step 2. If it ends with no record again, put the
        failure in `report.md` and mark this session as waiting (`mark-waiting`). Tell the owner
        in one line that the pair ended twice with no record and where to read its screen. Wait
        for his word.
      - `quiet` names `talk-turns.md`: it has not changed for 45 minutes. Read the screen of each
        pane of the pair (the harness file says how). An error of the seats (the harness file's
        `second-opinion`) on the defender's pane is `lem --repo WORKTREE seat failed SLUG planner`,
        on the reviewer's pane `lem --repo WORKTREE seat failed SLUG reviewer`, each with `--seat`
        the seat that `lem seat show` gave when that pane opened, which it still prints while no
        stand-in came after. Before either call apply the fallback check of `second-opinion`
        with the current limits in Constraints, including its `--only-fallback` under a limit.
        Then close the pair: on a seat to open, open the pair at step 2
        again, whose defender goes on from `talk-turns.md`; on `blocked: true`, take the block
        above. No error on either screen: run the same wait again, since a slow agent is no
        error. The 45 minutes are the guard's number for a session with no sign of work (the
        owner's, 2026-11-22), taken here as a guess for a talk.
   A task that becomes careful after its plan, by the owner's word, by the review's call or
   by an edit of `.lem/settings.toml`, gets no talk afterwards: the landing's full
   review reads the code that exists.
5. **A decision of the plan in doubt climbs the ladder, and the work goes on.** A decision the
   lead may take is logged with `--by lead` (`stages/build.md`, "A choice in the build", step 1).
   One in doubt takes `stages/ladder.md`, whose pick is taken at once and written into the plan,
   with the part of `## Rules and their places` of each rule or task it changes, that rule's
   search run again; only a pick the breaker stops (`stages/breaker.md`) holds the task. Then go
   on to step 6. A plan whose talk is due takes this step after the talk, for its own decisions.
   A question the plan talk left open climbs the ladder like any other, with the two positions as
   its facts, and the defender takes it before it stops. A design choice about a decision of the
   plan (a layer over a decision with no cite, a decision two questions named, or a changed
   decision that brought issues of its own) is an honest comparison of both sides, the ladder's
   two options: the kept decision with each mechanism that guards it, and the reversed decision
   with the tasks and the criteria it changes and each issue the reviewer raised against it. The
   kept decision is the one the plan holds as the talk left it, after its repairs, never the one
   it held before them. The pick of level 1 is the kept decision: the plan stands until a level
   settles otherwise, and the defender is one of the two positions that did not settle. The
   defender writes the reversed decision into the plan when a level picks it, and trips the
   breaker when it changes the rule of an approved criterion.
6. **Go on to `build`.** Run `lem --repo WORKTREE task move SLUG building --line "lead: builder"`.
