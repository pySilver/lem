# A mockup the owner clicks before his yes

careful: yes, because the owner called it careful (2026-12-14), and it bends his sketch ruling of 2026-12-07 in `docs/rulings/rulings.md` ("A change bends a ruling of the owner"), adds a key to the ask record that the release before must still read ("A task's record is lost or wrong"), and puts a new decision of his, "it is right", before the criteria ("A decision that is the owner's is taken without him").

## Acceptance criteria

Size: full, because the interview gets a new round, the criteria page and the briefs read its file, and the change bends the owner's sketch ruling of 2026-12-07.

1. The first questions of an interview hold "A mockup first?" with Lem's guess of its kind, by a rule the interview text states: "clickable" when the outcome has a click that changes what the person sees, "a quick look" (a static mockup) when it is one screen with nothing to change, and no question when no person sees the outcome. The task "the board gets an Update button with a confirm" gets "A mockup first? Lem's guess: clickable"; "a chip on the board's card" gets "a quick look"; "a failed push is tried once more" gets no such question.
   ```mermaid
   flowchart TD
     A["The first questions of an interview"] --> B{"Does a person see the outcome?"}
     B -->|"no"| C["No mockup question"]
     B -->|"yes"| D{"Does a click change what the person sees?"}
     D -->|"yes"| E["A mockup first? Lem's guess: clickable"]
     D -->|"no"| F["A mockup first? Lem's guess: a quick look"]
   ```
   - no test: a rule of a stage file (`skills/lem/stages/interview.md`), whose test is a real task.
2. His answer "no mockup" keeps today's interview: the criteria page shows the static sketch, marked "Sketch, not the product", as now. His answer that changes the kind ("clickable" for Lem's "a quick look") gives the kind he named.
   - no test: a rule of a stage file, whose test is a real task.
3. When Lem cannot show the outcome with made-up data, it says why in one line in the task's session, makes no mockup, and the interview goes on as after "no mockup": an outcome that needs a real repository's merge state gets "No mockup: the outcome needs a real repository's state".
   - no test: a rule of a stage file, whose test is a real task.
4. After his yes to a mockup, and after the brainstorm when one ran, Lem makes the mockup before any criterion, from his ask, the scout's report and the brainstorm's pick: `mockup-1.html` with made-up data, marked "Mockup, not the product" on the page, opened as a Plannotator review over the task's session and put in the task's Inbox thread. In the Update task he clicks "Update to 0.4.34" in that review, and the confirm opens.
5. His notes on a version give the next version, and each version stays in the task's folder, until his "it is right" or his "cancel the task".
   1. He notes "name the version" on the confirm of `mockup-1.html`.
   2. Lem makes `mockup-2.html` with the confirm "Install Lem 0.4.34?", and opens it in a new review.
   3. He answers "it is right": the questions on the thing start.
   4. Or he answers "cancel the task": the task ends as his `/lem drop`, and nothing is built.
   ```mermaid
   flowchart TD
     A["A version of the mockup opens in a review"] --> B{"His answer"}
     B -->|"notes"| C["Lem makes the next version"]
     C --> A
     B -->|"it is right"| D["The questions on the thing start"]
     B -->|"cancel the task"| E["The task ends, nothing is built"]
   ```
   - no test: a rule of a stage file, whose test is a real task.
6. After "it is right", the interview asks only what the approved mockup does not answer, Lem writes the criteria from the mockup and his notes, and the criteria page shows the approved mockup, clickable as in its review, in the place of the sketch: in the Update task the criteria page holds `mockup-2.html` with "Install Lem 0.4.34?", and no static sketch.
7. The approved mockup is a file of the task that stays after the task ends and that the board lists: after the merge and the cleanup of the Update task, `mockup-2.html` is still in its folder, and the board's Artifacts tab shows it. A task folder that the release before wrote still reads in this release, and one this release writes still reads in the release before.
8. The lead's brief and each builder's brief name the approved mockup by its path as the design input, and the merge agent reads it as what the owner saw before the build: the builder of the confirm reads `mockup-2.html`. The mockup is never evidence: it is never in `media/`, a report, the pull request or its explainer page.
9. A task on the fast track, an autonomous task and a task with no interview get no mockup and no mockup question: "fix the typo in the README" on the fast track and the night's task "the board's Update button" both run as today.
   - no test: a rule of stage files, whose test is a real task.
10. The sketch ruling of 2026-12-07 in `docs/rulings/rulings.md` says the new rule, from the owner's pick of 2026-12-14, and the docs page that describes the sketch for a developer describes the mockup.
   - no test: a change of documents.

## How it works

The interview with a mockup round, between its first questions and the questions on the thing:

```mermaid
flowchart TD
  A["The first questions: careful, the stop, a brainstorm, a mockup"] --> B{"A brainstorm first?"}
  B -->|"yes"| C["The brainstorm ends at his pick"]
  B -->|"no"| D{"A mockup first?"}
  C --> D
  D -->|"no mockup, or Lem cannot show it"| Q["The questions on the thing"]
  D -->|"clickable or a quick look"| M["Lem makes mockup-N.html"]
  M --> R["He clicks it in a review over the session"]
  R --> S{"His answer"}
  S -->|"notes"| M
  S -->|"it is right"| T["task.md and the brief name the approved file"]
  S -->|"cancel the task"| X["The task is dropped"]
  T --> Q
  Q --> K["The criteria page: explainer, then the approved mockup"]
```

## Tasks

The rules two tasks share:

- **A version is a file at the top of the task's folder**, `mockup-N.html`, N from 1, the next
  number the folder does not hold. It is not an explainer page: `KINDS` of
  `src/lem/model/task/explainers.py` stays as it is, since the release before's `parsed()`
  (`NAMED`) reads only those five kinds, and its cleanup cuts each other file of `explainer/`.
- **One check of a version**, used by the mockup's ask (task 2) and by the criteria's ask
  (task 3): the file is there, its name has that form, it holds the words "Mockup, not the
  product", and it is at most `LIMIT` (2,097,152 bytes) by itself. Each document of a review keeps
  its own limit: the criteria's explainer keeps its own check (`too_large`).
- **The key `mockup`** of `Ask` in `src/lem/records/asks.py`: the name of the version the ask
  shows, `None` for every other ask and for each ask of the release before. `Frozen` sets no
  `forbid_unknown_fields`, so the release before reads an ask with the key and leaves it out
  (the two-release rule of `AGENTS.md`); no other record changes.
- **The approved version is named in `task.md` only**, in backticks (`` `mockup-2.html` ``). The
  cleanup of both releases keeps a file at the folder's top that a kept Markdown document names
  (`src/lem/model/retention/permitted.py`, `named_files`; `proof.paths_in`; the same code in
  v0.4.33), and `task.md` is in `COMMON` of both. No other kept document (`interview-notes.md`,
  `criteria.md`, `handoff.md`, `report.md`) names a version in backticks or as a link, so the
  earlier versions go at the cleanup (Lem's pick 7a, which his Approve took).

1. **A click in a mockup works where he answers.** Serves criteria 4 and 6. A proof, no product
   code: a builder makes a two-screen mockup (a button that opens a confirm), and shows, with
   pictures in its report: (a) in a `plannotator annotate` review of the HTML file, opened in this
   session's agterm overlay as `src/lem/adapters/plannotator_pages.py` opens the criteria's page,
   a click opens the confirm, and a note on the confirm comes back in the review's feedback;
   (b) the same with the mockup after an explainer as the first document of one review (the
   criteria page's form, `PageFile.before`); (c) whether the Inbox thread of a test task, with
   the HTML file attached to a message, opens it with its scripts running and takes a note on
   it, at a phone's width. The earlier probe ran (a) in a headless Chrome only
   (`grilling/probe-listener.log` of the task's folder). The builder removes every process and
   file it made, its test thread too. Files: `reports/01-proof.md` and its pictures in `media/`
   of the task's folder. When (a) fails, no option keeps criterion 4: the lead trips the breaker
   (`stages/breaker.md`). The result of (c) picks the path of task 2 (decision 1).
2. **The mockup's ask.** Serves criteria 4 and 5. `lem ask put SLUG --file FILE --mockup NAME`
   puts the question "Is the mockup right?" (its notes, "it is right", "cancel the task") with
   the version `NAME`: it refuses a version the shared check refuses, writing nothing, and keeps
   `mockup` on the ask. The ask is a page of the talk: its one place is the task's Inbox thread,
   with the version attached (`Ask.attachments`), and `lem ask page SLUG ID` at the Mac shows it
   over the session. On path A of decision 1 that view is the thread, as for each talk's page
   today; on path B it is a `plannotator annotate` review of the version, with the question after
   it, and an answer there is taken by `lem ask took` as an answer on a page, which withdraws the
   question in the Inbox. His notes on the version come back in `took`, each with the part of the
   mockup it sits on. Files expected: `src/lem/records/asks.py`, `src/lem/cli/ask/put.py`,
   `src/lem/app/asks/put.py`, `src/lem/app/asks/page_start.py`, a new module beside
   `src/lem/app/asks/explainer_checks.py` for the shared check, `src/lem/model/asks/` for the
   reading of the feedback. Case: the put of `mockup-1.html` with no mark is refused; the put of
   a marked one keeps `mockup` and attaches the file. Tests after: where the refusal and the
   feedback's reading sit decides where their tests go.
3. **The criteria page shows the approved mockup.** Serves criterion 6. `lem ask put SLUG
   --criteria --explainer NAME --mockup NAME` keeps `mockup` on the criteria's ask, and its page
   opens one review of the explainer, then the approved version, then the questions (the order
   of `PageFile.before`); the move to his Inbox while he is away attaches the version beside the
   explainer. An ask with no `mockup` opens as today, with the sketch in its explainer. Files
   expected: `src/lem/app/asks/criteria_put.py`, `src/lem/app/asks/page_start.py`,
   `src/lem/model/asks/moved_criteria.py`, the shared check of task 2. Case: the Update task's
   criteria page holds `mockup-2.html` after `criteria-1.html`. Tests after: built on task 2's
   check. Runs after task 2: both change `src/lem/cli/ask/put.py` and `page_start.py`.
4. **The approved mockup outlives the task, on the board and in each part.** Serves criteria 7
   and 8. The board's Artifacts tab gives `mockup-N.html` a place in its Criteria section, titled
   "Mockup N" (`src/lem/board/views/artifacts/spots.py`), shown as the tab shows an HTML file
   (`kinds.py`, `HTML`). A split gives each part the approved version under its own name, and the
   part's `brief.md` the line `mockup:` of the feature's (`src/lem/app/tasks/split_files.py`,
   which copies only `CARRIED` today). Nothing names a version in the pull request: its pages are
   `explainer/` pages that its text names (`pr_explainers.names`, `merge_facts.explainers_of`),
   and a version is not one. Case: a landed task whose `task.md` names `mockup-2.html` keeps it
   and loses `mockup-1.html` at the cleanup. Files expected: `spots.py`, `split_files.py`. Tests
   after: the retention case may be held already by the tests of `named_files`. Runs beside
   task 2: no common file.
5. **The interview's mockup round.** Serves criteria 1 to 6 and 9. `skills/lem/stages/interview.md`,
   step 2: a fourth first question, "A mockup first? Lem's guess: KIND", with the rule of
   criterion 1 in its text, "a quick look (one static page, nothing to click)" in his words (pick
   1a), how a quick look differs from the sketch (pick 2a), no question when Lem sees that
   made-up data cannot show the outcome, said in one line (pick 3a), and the questions on the
   thing kept out of that first ask when the guess is a mockup, as they are for "Brainstorm
   first" (Astra's obstacle at `interview.md:45-49`); step 6, "The sketch": with an approved
   mockup, the criteria's ask names it (task 3) and the explainer holds no sketch; "Without him":
   no mockup question. A new file `skills/lem/stages/mockup.md`, read only when he says yes to a
   mockup: the version made with `load-skill` of plannotator-visual-explainer ("Mockups"), from
   his ask, `scout.md` and `brainstorm.md`; its mark; its file in the task's folder under
   `.lem/state/`, which git ignores (pick 4a); the ask of task 2; his notes to the next version;
   his "it is right", which writes the approved file's name into `task.md`, `directions.md` and
   `brief.md` (the line `mockup: PATH`, since `brief.md` was written before the interview, Astra's
   obstacle at `new.md:363-373`); his "cancel the task" (pick 5a), which is his `/lem drop`; then
   the questions on the thing, which ask only what the approved mockup does not answer.
   `skills/lem/stages/brainstorm.md`, step 6: after a way, the mockup round comes before the
   questions on the thing when he said yes to one. `skills/lem/stages/new.md`, the fast track's
   move to the standard track: no mockup question, since an approved criterion exists.
   `skills/lem/harness/claude-code/ask-owner.md`: the mockup's ask, its place and its answers.
   Runs after tasks 2 and 3, whose commands it names.
6. **The briefs and the merge agent read the approved mockup.** Serves criterion 8.
   `skills/lem/prompts/lead.md`, step 2, and `skills/lem/stages/plan.md`, step 1: the approved
   mockup named by `brief.md`'s `mockup:` line is the design input the plan follows.
   `skills/lem/stages/build.md`, step 2: each builder's brief names it by its path beside the
   Outcome and the cases, and a builder of what a person sees builds to it.
   `skills/lem/prompts/merge.md`: the approved mockup is what the owner saw before the build,
   beside the sketch, never a picture of the change. `skills/lem/prompts/writing.md`, "A sketch":
   a mockup is never evidence, never in `media/`, a report, the pull request or its explainer
   page. `skills/lem/stages/feature.md`: a part's lead gets the approved mockup in its folder
   (task 4). Runs after task 5: both change the words of the round.
7. **The documents** (the writer). Serves criterion 10. `docs/rulings/rulings.md`: the bullet of
   2026-12-07 on the sketch says the new rule, from his pick "Mockup first" of 2026-12-14, in its
   place under "The board and the pages for him", and the bullet of 2026-12-11 on question pages
   stays (the mockup's page carries no explainer). `docs/when-lem-needs-you.md`, "The explainer
   page": a visible result shows the approved mockup, or the sketch when he said "no mockup";
   and the mockup round, with its three answers. `docs/flow.md`: the interview starts with four
   choices, not three (Astra's obstacle at `flow.md:48-53`). Each changed page looked at on the
   built site at the phone widths 375, 390 and 430, a tablet's and a desktop's.

## Decisions

1. **Where he answers a version: one place, the task's Inbox thread, shown at the Mac.** Criterion
   4 says both "a Plannotator review over the task's session" and "put in the task's Inbox
   thread"; his ruling says a question has one place. The ask is a page of the talk, which today
   lives in the thread and shows over the session; task 1 (c) decides the view at the Mac: path A,
   the thread itself, when it runs the attached version's scripts and takes a note on it; path B,
   an annotate review of the version, when it does not. Neither sends a question twice. Rests on
   `docs/rulings/rulings.md`, "A question of a task has one place", and the ask's `at_mac`.
2. **A version is no explainer page.** A new kind in `KINDS` is a new form that the release
   before does not parse; a file at the folder's top, named by `task.md`, is kept by the cleanup
   of both releases with no new code. Rests on `permitted.named_files` at v0.4.33 and now.
3. **Criterion 5's words follow pick 5a.** His Approve took Lem's pick 5a ("cancel the task", not
   "drop it", in the sentence and in step 4), and the approved text still said "drop it". The
   lead recorded the change with `lem decisions criterion` (decision 6 of the record), so the pull request lists it.
4. **Pick 3a is no change of a criterion.** Criterion 3 says what Lem does when made-up data
   cannot show the outcome; pick 3a says Lem then asks no mockup question first. Logged as
   decision 7 of the record; decisions 2 and 5 are its decisions 8 and 9.
5. **The lead's brief gets one line after the interview.** `brief.md` is written before the
   interview (`stages/new.md`, step 6), so the mockup round adds `mockup: PATH` to it at "it is
   right". Nothing in Lem parses `brief.md` by its lines (read: `resume_reads.BRIEF` and the
   board's `spots.py` only name it).

## What it will not verify

- A whole interview with a mockup round on a real task: the stage files' test is a real task
  (`AGENTS.md`, "Checks").
- His phone beyond task 1 (c): the Inbox's own drawing of an attachment is Plannotator's.
