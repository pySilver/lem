# An explainer only where the owner approves: the criteria, a changed criterion, a breaker and the pull request

careful: yes, because the change rewrites his ruling of 2026-12-07 on an explainer at each approval ("A change bends a ruling of the owner"), and the pull request's page gets the verdict and the checks as Lem's own lines ("A pull request says green when it should not"); he also called the task careful in his interview (2026-12-12).

## Acceptance criteria

Size: full, because the app's rule for a page, six stage and skill texts, the landing's page, the rulings and seven pages of the docs change.

1. A question page goes to the owner with no explainer. The interview's page of task "gift-notes", with three questions and no `--explainer`, goes to his Inbox thread and shows over the session. The same holds for the brainstorm's page of ways, a choice after an investigation, an expert comparison, and a question in his Inbox after his yes.
2. A page that asks his approval still needs its explainer. The criteria's page of "gift-notes" with no explainer is refused with `explainer-missing`, and nothing goes out.
3. A criterion changed after a breaker is an approval, and its page still needs its explainer, although Lem keeps that explainer as kind `question`.
   1. Breaker 1 of "gift-notes" changes criterion 3, which holds a chart.
   2. The session puts the change's page with no explainer.
   3. Lem refuses it with `explainer-missing`, as in criterion 2.
4. A plan he asked to read waits for him with no explainer. `lem task plan-waits gift-notes --summary plan-summary.md` puts the plan's wait and its message in his Inbox; with `--explainer plan-1.html` the message still carries that page.
5. When he asks for an explainer on a question page, the session makes one, keeps it in the task and puts the ask again with it. His "explain this" on the interview's page of "gift-notes" gives `interview-1.html` on the board's Explainers card and in the thread.
6. A breaker's document keeps its explainer. Breaker 1 of "gift-notes" with no page is refused, as today.
7. The criteria's explainer opens with the story of what the task builds and why, and names each criterion as a step of that story. The explainer of "gift-notes" opens with "The export gets the gift note of each order, because the shop prints it on the packing slip", and its Today and After name criteria 1 to 3.
8. In `criteria.md`, each criterion with branches has its flowchart under it, and each criterion with more than one condition has its numbered step story. The criterion "a merge that is not green calls the owner" has a chart with the two branches, green and not green.
9. The pull request's page has one form, in this order: the verdict, green or not green, with its reasons; the checks; each criterion with its proof; each decision; Today and After; what is open. The page of "gift-notes" opens with "Not green: the criteria changed after the personas' read", then "Checks: 6 levels passed".
10. The pull request's page has a flowchart only when the change alters the steps of a run, and a screenshot only when a person sees the change.
    1. A fix of a typo in `README.md` gets neither.
    2. A new column in the board's waits view gets a screenshot and no flowchart.
    3. A new order of the landing's steps gets a flowchart and no screenshot.
11. `docs/rulings/rulings.md` holds his rulings of 2026-12-11, and its bullet of 2026-12-07 says that an explainer comes at the criteria, a changed criterion, a breaker and each pull request, and nowhere else unless he asks.
12. The pages of `docs/` that describe explainers describe the new state. `docs/when-lem-needs-you.md` no longer says that each page and each question in his Inbox comes with an explainer.
13. A question page that a session of the release before puts with its explainer still goes out with it. A session of Lem 0.4.30 puts the interview's page of "gift-notes" with `--explainer interview-1.html`, and the page and its thread show that explainer, as today.

## How it works

The app tells an approval from a question by the write that puts the ask, not by the stored kind
of its explainer: `placed` (every ordinary `lem ask put`) stops asking for one, while
`criteria_kept` (the criteria's ask) and the change's put (`app/asks/change_ask.py`) keep the
refusal. A plan's wait and a breaker share one rule today (`app/tasks/stop_page.py`); the plan's
side lets a missing page through, and the breaker's keeps it.

```mermaid
flowchart TD
  A["A page goes to the owner"] --> B{"Which write puts it?"}
  B -->|"lem ask put: a question, the brainstorm, a choice"| C["It goes with no explainer, or with the one named"]
  B -->|"lem task plan-waits"| C
  B -->|"the criteria's ask, or a changed criterion that is a page"| D{"Is its explainer there?"}
  B -->|"lem decisions breaker"| D
  D -->|"no"| E["Refused: explainer-missing"]
  D -->|"yes"| F["It goes with its explainer"]
  C --> G{"Does it name an explainer whose file is gone?"}
  G -->|"yes"| E
  G -->|"no"| F
```

The pull request's page gets its verdict and its checks from Lem, as it gets each decision today:
`lem land explainer` writes them into the lines it gives the page's builder, and `lem land
explainer --made` keeps no page whose drafts leave out the verdict line, the checks line or a
decision taken for the owner. On a second look, what changed since his last look stays first, then
the form of criterion 9 (plan decision 6, by the gate).

## Tasks

1. **The app asks an explainer only of an approval** (criteria 1, 2, 3, 13). Tests first: criteria 1 and 3 are red on today's code (the interview's page is refused; the change of a charted criterion is a line), so a red test tells the builder what to make.
   - `src/lem/model/asks/explaining.py`: the missing-explainer refusal applies only to the writes that ask an approval; an ask that names an explainer whose file is gone is still refused in every write, and an ask with an explainer still carries its line and its attachment (criterion 13).
   - `src/lem/model/asks/placed.py`: `placed` stops refusing a page with no explainer; `criteria_kept` keeps it.
   - `src/lem/app/asks/change_ask.py`, `src/lem/model/asks/change_ask.py`: the change's ask of a criterion that has a chart on record carries that chart under its question, so the ask is a page (`kind.py`) and needs its explainer; a change of a criterion with no chart, picture or table stays a line, as today.
   - `src/lem/app/asks/change_follow.py` (`drafted_of`), `src/lem/model/asks/change_follow.py` (`explained`), `src/lem/model/asks/change_back.py` (`answered`): Lem's question after his No carries no explainer, no explainer's line and no attachment (plan decision 7).
   - `src/lem/app/asks/put.py`, `src/lem/app/asks/recorded.py`: an ask put with `--explainer` is a page, whatever its file holds (`kind.kind_of` reads only the file), so it goes where a page goes, the one place the explainer's line shows: in a talk, to his Inbox thread, shown over the session; else to his Inbox. A line in the session says only its prompt (`put.said`), so the explainer he asked for would not reach him (plan decision 4).
   - The help of `lem ask put --explainer` (`src/lem/cli/ask/`), and the docstrings of these modules, say the new rule.
2. **A plan's wait needs no page, a breaker's still does** (criteria 4, 6). Tests first: criterion 4 is red on today's code (`explainer-missing`, or a block with the skill missing).
   - `src/lem/app/tasks/stop_page.py`, `src/lem/model/task/stop_pages.py`: with no name, the plan's stop goes with no page and no block; the breaker's stop is refused, or blocked with the skill missing, as today. A name given is checked as today for both.
   - `stop_pages.taken`: a plan that waits with no page keeps taking no page later (plan decision 3); its words no longer say "as the release before put it".
   - `src/lem/app/tasks/plan_read.py`, `src/lem/cli/task/plan_waits.py`: docstrings and the `--explainer` help say the page is optional.
3. **The pull request's page gets the verdict, the checks and each decision from Lem** (criterion 9; criterion 10's words are task 4's). Tests after: where the verdict and checks lines are built and checked decides where their tests belong.
   - `src/lem/app/landing/explainer_given.py`: the lines file opens with the verdict, from the reasons `explainer_open.py` gives, in plain words with no Markdown mark (no `**`, no backtick), since the check reads the page as a person sees it (`model/landing/page_seen.py`, which drops tags and backticks but keeps asterisks): one line, `Green.` or `Not green:`, then each reason on a line of its own (criterion 9's "Not green: the criteria changed after the personas' read"), in the order `pr_head.verdict` puts them (the owner's choice to merge with the must-fix first), and the checks of the tip, from the landing's checks on record (`Checked.outcomes`), in one line of Lem's own words that holds no command and no output line: how many commands ran and that each passed (criterion 9's "Checks: 6 levels passed", as `Checks: 2 commands passed`), or which of them by its place failed with its exit, or `Checks: none on record`. Never `pr_results.checks_line`: it copies the last output line of a command (`app/landing/checks_run.py`, `outcome_of`), which can hold an absolute path, and the picture of the page is public and shows none (`skills/lem/prompts/landing-explainer.md`, step 3), so a held line that copies it would make the builder choose between the check and the rule; then each criterion with its proof, then each decision of the record, the owner's own among them, each with who took it (plan decision 5), then what keeps it from green.
   - `src/lem/app/landing/explainer_held.py`: `--made` refuses drafts that leave out the verdict line, a line of a reason, or the checks line, word for word (each reason is held, so a page that says `Not green:` and drops the reasons is refused), as it refuses a missing decision taken for the owner today; the owner's own decisions are not held (plan decision 5).
   - The brief of the explainer job names the request (`task.md`), whose Today and After the page tells (`skills/lem/stages/land.md`, the brief's lines).
4. **The stage and skill texts follow the rulings** (criteria 1, 3, 4, 5, 7, 8, 9, 10). No tests: each is a stage or skill text, whose test is a real task.
   - `skills/lem/harness/claude-code/ask-owner.md`, "The explainer": only the criteria's ask and the page of a changed criterion need one; a question page goes with none; when the owner asks for one ("explain this"), the session makes it with `lem task explainer --kind interview|question`, closes the ask (`lem ask close`), and puts the questions he has not answered again with `--explainer NAME` (plan decision 4). Under "His words that Lem could not read", his words that ask for an explainer of the page ("explain this"), under "Other", in the answer's box or typed in the session, are no answer of the question they stand under: the session runs no line of `unread` for them, that question still waits, and the order above follows; today the rule "Under 'Other', his words that name no option are his answer" would record them as his answer and take the question out of those put again (plan talk, question 7).
   - `skills/lem/stages/interview.md`: the interview's page with no explainer (step 3, around line 205); the criteria's explainer opens with what the task builds and why and names each criterion as a step (criterion 7); `criteria.md` gives each criterion with branches its chart and each with more than one condition its numbered case (criterion 8).
   - `skills/lem-brainstorm/SKILL.md` (line 120, "the explainer too"); `skills/lem/stages/plan.md` (step 3: `plan-waits` with no `--explainer` and no block; when he asks for a page of the plan, plan decision 3); `skills/lem/stages/breaker.md` (line 91: a changed criterion with a chart is a page and takes its explainer).
   - `skills/lem/prompts/landing-explainer.md`: the page's parts in the order of criterion 9, with "What changed since your last look" first on a second look (plan decision 6, by the gate); the decisions part tells each decision of the lines, then each line of the notes' `## Decisions` (plan decision 5); a flowchart only when the change alters the steps of a run, a screenshot of the product only when a person sees the change (criterion 10); the files fold last.
   - `skills/lem/prompts/writing.md`, `skills/lem/stages/land.md`, `skills/lem/stages/land-owner.md`: only where a line names an explainer on a question page or the page's old parts.
   - The word limits of `tests/unit/texts/word_limits.toml` hold for each text changed.
5. **The rulings and the docs describe the new state** (criteria 11, 12). The writer's task.
   - `docs/rulings/rulings.md`: the bullet of 2026-12-07 in "The board and the pages for him" ("A page that needs his read is a short, beautiful explainer ...") says that an explainer comes at the criteria, a changed criterion, a breaker and each pull request, and nowhere else unless he asks; new bullets for his rulings of 2026-12-11 under their groups, with his words where they are the rule: no explainer on a question page or the brainstorm ("During the interview I can always ask for explainer myself"), none on a plan to read ("This type of document is kinda weird to visualize"), the criteria with flowcharts, step stories and the story of what is built and why, and the merge report formatted first ("mostly formatting heavy and less media heavy"), in the form of criterion 9, with the bullet of 2026-12-08 kept as it is (plan decision 6).
   - `docs/when-lem-needs-you.md` (lines 167-190, 349, 415-417), `docs/phone.md` (51, 62, 71), `docs/install.md` (44), `docs/board.md` (97-114), `docs/pull-request.md` (14, 36), `docs/merge.md` (8, 68), `docs/settings.md` (335): each sentence that says a question page, a plan to read or each Inbox question comes with an explainer, or that gives the pull request's page its old parts. Each changed page is looked at on the built site at 375, 390 and 430 pixels, a tablet's width and a desktop's.

## Decisions

1. **"Shows over the session" in criterion 1 holds for a page of a talk.** The interview's page is a talk's page: it goes to his Inbox thread and `lem ask page` shows that thread over the session. A question after his yes goes to his Inbox alone (`app/asks/page_start.py:79-91`, `in_inbox`), and "the same holds" for it means the part that is the rule: it goes with no explainer, in its one place. No code of the place changes.
2. **A changed criterion is a page when it holds a chart on record.** Criterion 3's case needs the change of "a criterion which holds a chart" to be a page; today a criterion's chart is no part of its text (`model/criteria/digest.py:26-28`) and the change's ask is one line (`model/asks/change_ask.py`, `text_of`). The ask carries the chart that the record keeps under that criterion, so its kind is `page` (`model/asks/kind.py`, `draws`) and its explainer is required. The digest and the approval stay as they are (card O5a, not taken but not needed: the chart stays out of the mark).
   The chart is found by the criterion's text, never by its number, since a change that adds or removes a criterion moves the numbers after it (`model/decisions/applied.py`, `applied`) while the charts stay where the approval put them (`Approval.criteria`, each `Criterion.chart`). The text the change names as `was` is followed back through the earlier changes of the record, each `now` to its `was`, until it is the whole text (`digest.whole`, compared with `digest.same`) of a criterion of the newest approval; that criterion's chart is the one the ask carries. An added criterion (no `was`), or a text that reaches no criterion of the approval, has no chart, and its ask is a line, as today. (Plan talk, question 3.)
3. **A plan that waits with no page takes no page later.** `stop_pages.taken` refuses a second page today so that the record and the message that went name one page (decision 21 of `docs/plans/2026-12-07-explainer-at-each-approval.md`). When he asks for a page of a plan that waits, the session makes it and keeps it (`lem task explainer --kind plan`), which shows it on the board's Explainers card, and answers him with its link in the thread; the wait and its message stay as they went. Undo: let `taken` accept a first page on a hold with none, and send the message again.
4. **His "explain this" closes the ask and puts it again.** `ask-owner.md` already gives this order for a page whose explainer file is gone (close the ask, make the page, keep it, put the ask again with the new name), and a close before the put leaves no second ask that waits (`model/asks/kept.py:33-46`). The questions he answered stay answered: only the open ones are put again. The ask put again is a page because it names an explainer (task 1, `put.py`), also when one question in words is all that is left, which alone would be a line in the session whose explainer nobody sees (plan talk, question 6).
5. **"Each decision" in criterion 9 is each decision on record and each line of the notes' `## Decisions`.** The notes hold what the record does not, the lead's call on whether the task is careful among them (`skills/lem/stages/land.md`, step 6), and the pull request carries them (`app/landing/pr_folds.py`); the page's builder already reads `notes.md`, so `landing-explainer.md` (task 4) tells those lines under the decisions after the record's, and the page never says "no decisions" while the notes hold one (plan talk, question 10). The lines give the owner's own decisions too, each with who took it; `--made` holds only the verdict line, the checks line and the decisions taken for him (`pr_decisions.taken_for`), since the topic is "one taken for him is missing from the pull request he reads".
6. **On a second look, what changed comes first** (decision 5 of the task's record, by the gate, from his ruling of 2026-12-08). Criterion 9's example is a first look.
7. **The question after his No on a change carries no explainer.** It is a question page, and he chose "Every question page" (`directions.md`). Today it carries the change's explainer, its line and its attachment (`app/asks/change_follow.py`, `drafted_of`; `model/asks/change_follow.py`, `explained`; `model/asks/change_back.py`, `answered`) only because the rule of today refuses a page with no explainer and the write of his answer makes none; with that rule gone for a question, the carry goes too (plan talk, question 8). An ask of that kind already on record keeps what it carries.
8. **The defect of `src/lem/model/landing/green.py:110-138`** (a criterion changed after the personas' read stays green when the owner approves the change after a breaker; `outside.md`) is outside the request: the polish pass takes it, by rule 6 of the builder's standing rules.

9. **The page of a pull request that Lem 0.4.26 opened keeps its form of today.** That path (`app/landing/explainer_run.py`, `run`, to `explainer_page.py`) names a builder only for the tip of the newest read that calls the owner when no page of that tip is made; every proposal since Lem 0.4.27 makes the page of its tip before `propose` (`model/landing/explainer_row.py`), so only a request of 0.4.26 still open takes it. It has no lines file, so no verdict or checks line to hold, and the request's own text already opens with its verdict and its results (`app/landing/pr_head.py`, `pr_results.py`). `landing-explainer.md` keeps its sentence for that brief as it is, and the form of criterion 9 is the form of every page a proposal makes (plan talk, question 11). Undo: give that path a lines file from the proposal on record.

## What this plan will not verify

- The look of an explainer a session makes (the criteria's story, its charts): the first real task after the merge shows it; no test reads a page's prose.
- That the owner asks for an explainer when he wants one: his word (2026-12-11) is the source.
