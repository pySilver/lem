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
   - no test: the making and the showing of a version, no topic: the version is made by a stage rule (`skills/lem/stages/mockup.md`), whose test is a real task, and what the owner sees of it in his Inbox thread is shown by the pictures of task 1's proof in `media/` of the task's folder (`proof-c-thread-desktop.png`, `proof-c-confirm-after-tap-375.png`); the put of the ask takes no answer of his: the reading of his answer is criterion 5's test, and the key `Ask.mockup` it writes is criterion 7's.
5. His choice with his notes on the version's card gives the next version, and each version stays in the task's folder, until his "it is right" or his "cancel the task". He answers a version only on its card in his Inbox, with one choice and his notes in the same reply: "change it" needs a note, and notes with no choice, or words he types in the session, are no answer, so Lem records nothing and says in one line where he answers.
   1. He picks "change it" on the card of `mockup-1.html`, with the note "name the version" on its confirm in the same reply.
   2. Lem makes `mockup-2.html` with the confirm "Install Lem 0.4.34?", and opens it on a new card.
   3. He picks "it is right": the questions on the thing start.
   4. Or he picks "cancel the task": the task ends as his `/lem drop`, and nothing is built.
   5. Or he replies "looks good" in the thread with no choice: Lem records nothing, and says in one line that he answers on the card.
   ```mermaid
   flowchart TD
     A["A version of the mockup opens on a card in his Inbox"] --> B{"His choice on the card"}
     B -->|"change it, with his notes"| C["Lem makes the next version"]
     C --> A
     B -->|"it is right"| D["The questions on the thing start"]
     B -->|"cancel the task"| E["The task ends, nothing is built"]
     B -->|"notes with no choice, or words typed in the session"| F["Lem records nothing and says where he answers"]
     F --> B
   ```
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/asks/test_mockup_end.py` in `tests/unit/asks/test_mockup_end.py`
6. After "it is right", the interview asks only what the approved mockup does not answer, Lem writes the criteria from the mockup and his notes, and the criteria page shows the approved mockup, clickable as in its review, in the place of the sketch: in the Update task the criteria page holds `mockup-2.html` with "Install Lem 0.4.34?", and no static sketch.
   - no test: what the owner sees on the criteria page (the explainer, then the approved version, then the questions with the Esc line), no topic: his yes to the criteria is still his own pick on that page, the criteria are written from the mockup by a stage rule (`skills/lem/stages/interview.md`, step 4), whose test is a real task, and the form of that review is shown by the picture of task 1 (b) in `media/` of the task's folder (`proof-b-explainer-first-note-on-the-confirm.png`).
7. The approved mockup is a file of the task that stays after the task ends and that the board lists: after the merge and the cleanup of the Update task, `mockup-2.html` is still in its folder, and the board's Artifacts tab shows it. A task folder that the release before wrote still reads in this release, and one this release writes still reads in the release before.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/store/test_young_cut.py::test_the_approved_mockup_stays_at_each_cut_and_the_earlier_versions_go` in `tests/unit/store/test_young_cut.py`
   - test: `.venv/bin/python -I -B tests --level contract tests/contract/test_mockup_read_by_release.py` in `tests/contract/test_mockup_read_by_release.py`
8. The lead's brief and each builder's brief name the approved mockup by its path as the design input, and the merge agent reads it as what the owner saw before the build: the builder of the confirm reads `mockup-2.html`. The mockup is never evidence: it is never in `media/`, a report, the pull request or its explainer page.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_merge_facts.py::test_the_merge_brief_gives_the_review_files_decisions_pages_topics_and_bar` in `tests/unit/landing/test_merge_facts.py`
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
  S -->|"it is right"| T["directions.md names the approved file"]
  S -->|"cancel the task"| X["The task is dropped"]
  T --> Q
  Q --> K["The criteria page: the explainer and the approved mockup, in the order task 1 proved"]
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
- **The approved version is named by one line of `directions.md`**, ``The approved mockup:
  `mockup-2.html` (his "it is right")``, a name relative to the task's folder: his "it is right" is
  his pick, a direction (`stages/interview.md`, step 3, writes a line for each and rewrites none).
  One function reads that line, `approved(text) -> str | None` in a new module beside
  `src/lem/model/task/explainers.py`, and three readers take it (plan talk, question 2):
  - the cleanup keeps the file that line names (task 4): today it keeps no file that `task.md` or
    `directions.md` names, since `src/lem/app/retention/named.py:documents_of` reads only
    `report.md`, `merge-review.md` and the investigation's report for paths, and reads `task.md`
    for pictures only, which `proof.picture` never takes from an HTML name. `directions.md` joins
    `permitted.COMMON` (the ladder's pick on question 2, decision 10 of the record): the cut of a
    young quiet task runs again at each prune (`app/retention/run.py:pruned`, `chosen.py:due`), so
    a line whose file the first cut removed would name nothing at the second. The earlier versions
    go at the cleanup (Lem's pick 7a, which his Approve took);
  - `lem task split` copies the version that line names into each part's folder under its own
    name, beside `directions.md`, which `CARRIED` copies already, so the line names a file of the
    part's own folder (task 4);
  - a resume carries the version that line names, beside `directions.md` (`app/tasks/carry.py:read_whole`,
    which lists its files by itself), and a dropped task keeps only that version, by the cleanup's
    reader above (task 4; the ladder's pick on question 10, decision 13 of the record).
  The lead (`prompts/lead.md`, step 2, reads `directions.md` already), each builder's brief, each
  landing job (`prompts/landing.md`) and the merge agent (`merge_facts.TASK_FILES` gains
  `directions.md`) read the approved version from that line (tasks 4 and 6). The lead's brief
  names it too, as criterion 8 says: at "it is right" the round adds the relative line
  `mockup: mockup-N.html` to `brief.md`, which a resume keeps as it is and which names the file
  the resume carries into the new task's folder (`app/tasks/carry.py:rebriefed` rewrites only the
  task's own lines). The landing's brief names it the same way (task 6).
  A known limit, not guarded: the release before's cleanup reads no such line, so a task that
  lands under this release and is cleaned by the release before (a Mac taken back to it between
  the merge and the cleanup, which the server runs at once) loses the approved version; that
  release still reads the folder.

1. **A click in a mockup works where he answers.** Serves criteria 4 and 6. A proof, no product
   code: a builder makes a two-screen mockup (a button that opens a confirm), and shows, with
   pictures in its report, each review in the form Lem opens it, with the question document after
   the version, as `src/lem/app/asks/page_made.py:annotated` always adds it: (a) in a
   `plannotator annotate` review of the HTML file, opened in this session's agterm overlay as
   `src/lem/adapters/plannotator_pages.py` opens the criteria's page, a click opens the confirm,
   and a note on the confirm comes back in the review's feedback; (b) the same with the mockup
   after an explainer in one review (the criteria page's form, `PageFile.before`), and, when that
   fails, with the mockup as the review's first document and the explainer after it; (c) whether
   the Inbox thread of a test task, with the HTML file attached to a message, opens it with its
   scripts running and takes a note on it, in the agterm overlay and at the phone widths 375, 390
   and 430, and whether a reply with a note on the version and no pick leaves the question open
   in the Inbox (task 2's withdrawal rests on it). Every Inbox of the proof is a private one, of a data folder of its own with its
   connection off, as `tests/contract/plannotator_program.py:Program.inbox` starts one, never the
   owner's Inbox, which would send his phone a push that no later step takes back. The earlier
   probe ran (a) in a headless Chrome only (`grilling/probe-listener.log` of the task's folder).
   The builder removes every process and file it made. Files: `reports/01-proof.md` and its
   pictures in `media/` of the task's folder. What the results decide:
   - (c) holds: path A of decision 1, whatever (a) gave; criterion 4 is kept.
   - (c) fails: no path keeps both criterion 4's "put in the task's Inbox thread" at the Mac and
     his direction "also on the phone" with one place for the answer (decision 1, path B); the
     lead trips the breaker (`stages/breaker.md`) with path B as its option when (a) holds, and
     with no option when (a) fails too.
   - (b) fails in both orders: no form shows the approved mockup clickable on the criteria page;
     the lead trips the breaker for criterion 6.
2. **The mockup's ask.** Serves criteria 4 and 5. `lem ask put SLUG --file FILE --mockup NAME`
   puts the question "Is the mockup right?" (its notes, "it is right", "cancel the task") with
   the version `NAME`: it refuses a version the shared check refuses, writing nothing, and keeps
   `mockup` on the ask. The ask is a page of the talk (`at_mac`): its one place is the task's
   Inbox thread, with the version attached (`Ask.attachments`), and `lem ask page SLUG ID` at the
   Mac shows that thread over the session, as for each talk's page today (path A of decision 1;
   path B is the breaker's option of task 1, and no part of this build). The question's options
   are "Change it", "It is right" and "Cancel the task". **The end of a version's ask has its own
   reading**, as the criteria's has (`src/lem/app/asks/criteria_took.py`): notes on the version
   with no pick read as "Change it" with those notes, in the page's end and in a reply of the
   Inbox alike, where today a note with no pick ends nothing (`model/asks/page_read.py:read_page`
   gives `NO_PART`, which `app/asks/page_took.py:questions` refuses; `model/asks/picked.py:pick_of`
   and `answer_owes.py:owes` leave the question open); a pick of "It is right" or "Cancel the
   task" is that answer, with any notes beside it; a pick of "Change it" with no note on the
   version is no answer, and the question stays open. When Lem takes a reply of the Inbox with
   notes and no pick as "Change it" and task 1 (c) showed that the Inbox leaves such a question
   open, Lem withdraws that version's question in the Inbox, as it withdraws one it took from
   elsewhere (`model/asks/answer_owes.py:withdrawal_of` owes none for an Inbox answer today), so no
   old question stays answerable beside the next version (the ladder's pick on question 5,
   decision 14 of the record). Each of the three answers the ask, so no
   version's ask still waits and `record_files.ask_files` keeps no earlier version at the cleanup.
   His notes come back in `took`, each with the part of the mockup it sits on, and the next
   version is a new ask. Files expected: `src/lem/records/asks.py`, `src/lem/cli/ask/put.py`,
   `src/lem/app/asks/put.py`, `src/lem/app/asks/page_start.py`, a new module beside
   `src/lem/app/asks/explainer_checks.py` for the shared check, a new module of
   `src/lem/model/asks/` for the reading of a version's end, which `page_took.py` and the Inbox's
   reading of a reply call. Cases: the put of `mockup-1.html` with no mark is refused; the put of
   a marked one keeps `mockup` and attaches the file; an end with the note "name the version" and
   no pick reads as "Change it" with that note, on the page and in the Inbox, and closes the ask;
   "Change it" with no note is no answer.
   Tests after: the reading's case is a unit case of its function (criterion 5's test line).
3. **The criteria page shows the approved mockup.** Serves criterion 6. `lem ask put SLUG
   --criteria --explainer NAME --mockup NAME` keeps `mockup` on the criteria's ask, and its page
   opens one review of the explainer, then the approved version, then the questions (the order
   of `PageFile.before`; task 1 (b) proved that order, `reports/01-proof.md`); the move to his
   Inbox while he is away attaches the version beside the explainer. The review opens each
   document in Plannotator's Annotate mode, where his first click on the mockup pins a comment
   (task 1, the same report), so the questions' document of an ask with `mockup` holds one line
   first, "Press Esc, then click the mockup", which Lem writes (decision 16 of the record). An
   ask with no `mockup` opens as today, with the sketch in its explainer. Files
   expected: `src/lem/app/asks/criteria_put.py`, `src/lem/app/asks/page_start.py`,
   `src/lem/model/asks/moved_criteria.py`, the shared check of task 2. Case: the Update task's
   criteria page holds `criteria-1.html`, then `mockup-2.html`, then the questions with the Esc
   line (the ladder's pick on question 4, decision 12 of the record). Tests after: built on task 2's
   check. Runs after task 2: both change `src/lem/cli/ask/put.py` and `page_start.py`.
4. **The approved mockup outlives the task, on the board and in each part.** Serves criteria 7
   and 8. The board's Artifacts tab gives `mockup-N.html` a place in its Criteria section, titled
   "Mockup N" (`src/lem/board/views/artifacts/spots.py`), shown as the tab shows an HTML file
   (`kinds.py`, `HTML`). The shared function `approved` reads the line of `directions.md` (the
   rules two tasks share), and three readers take it:
   - the cleanup: `src/lem/app/retention/named.py` reads the task's `directions.md` for that one
     line, and the file it names at the folder's top is kept (`permitted.kept`, through the named
     paths), no other path of `directions.md`;
   - the split: `src/lem/app/tasks/split_files.py:copied` copies the version the feature's line
     names into each part's folder under its own name, beside `directions.md`;
   - the resume: `app/tasks/carry.py:read_whole` carries the version the line names, beside
     `directions.md`; a dropped task keeps only that version, by the cleanup's reader;
   - `directions.md` joins `permitted.COMMON`, so the line is still there at each later cut.
   Nothing names a version in the pull request: its pages are `explainer/` pages that its text
   names (`pr_explainers.names`, `merge_facts.explainers_of`), and a version is not one. Cases: a
   landed task whose `directions.md` names `mockup-2.html` keeps it and loses `mockup-1.html` at
   the cleanup, read through `named.named_of` and `permitted.kept` from a folder on disk, not by a
   name passed to `named_files`, and still keeps `mockup-2.html` at a second cut; a part of a
   split whose feature's line names `mockup-2.html` has that file in its own folder; a resume of
   a dropped task with `mockup-1.html` and `mockup-2.html` carries only `mockup-2.html`. Files
   expected: `spots.py`, `split_files.py`, `app/retention/named.py`, `permitted.py`, `carry.py`,
   the new module of `approved`. Tests after: the
   cleanup's case reaches "A task's record is lost or wrong". Runs beside task 2: no common file.
5. **The interview's mockup round.** Serves criteria 1 to 6 and 9. `skills/lem/stages/interview.md`,
   step 2: a fourth first question, "A mockup first? Lem's guess: KIND", with the rule of
   criterion 1 in its text, "a quick look (one static page, nothing to click)" in his words (pick
   1a), how a quick look differs from the sketch (pick 2a), no question when Lem sees that
   made-up data cannot show the outcome, said in one line (pick 3a), and the questions on the
   thing kept out of that first ask when the guess is a mockup, as they are for "Brainstorm
   first" (Astra's obstacle at `interview.md:45-49`). **The round sits at the one entry of the
   questions on the thing** in step 2: when his yes to a mockup holds and no version is approved,
   the round comes first. Every return of `stages/brainstorm.md` goes to that entry already (step
   1's three ways on, and step 6's way, his no to "do nothing", no pick and "no brainstorm ran"),
   so that file changes nothing, and no path skips the round. Step 2 also says that a task that
   was on the fast track gets no mockup question, whether its builder moved it
   (`stages/new.md`, the fast track's move) or his word did (`stages/correct.md`, "His word for
   the standard track"), and both places say so in one line. Step 4, the criteria: they are
   written from the approved mockup and his notes on each version too, beside his words, the
   directions, the profile and the report, and each note the approved version took is the words
   or the example of a criterion (in the Update task, "Install Lem 0.4.34?" in criterion 6's
   example). Step 6, "The sketch": with an approved mockup, the criteria's ask names it (task 3)
   and the explainer holds no sketch; "Without him": no mockup question. A new file
   `skills/lem/stages/mockup.md`, read only when he says yes to a mockup: the version made with
   `load-skill` of plannotator-visual-explainer ("Mockups"), from his ask, `scout.md` and
   `brainstorm.md`; its mark; its file in the task's folder under `.lem/state/`, which git
   ignores (pick 4a); the ask of task 2; his notes on each version, written with his words into
   `interview-notes.md`, then the next version; his "it is right", which writes the line ``The
   approved mockup: `mockup-N.html` (his "it is right")`` into `directions.md` (the rules two tasks
   share) and the line `mockup: mockup-N.html` into `brief.md`; his "cancel the task" (pick 5a), which is his `/lem drop`;
   then the questions on the thing, which ask only what the approved mockup does not answer.
   `skills/lem/harness/claude-code/ask-owner.md`: the mockup's ask, its place and its answers.
   Runs after tasks 2 and 3, whose commands it names.
6. **The briefs and the merge agent read the approved mockup.** Serves criterion 8.
   `skills/lem/prompts/lead.md`, step 2, and `skills/lem/stages/plan.md`, step 1: the approved
   mockup named by the line of `directions.md` is the design input the plan follows.
   `skills/lem/stages/build.md`, step 2: each builder's brief names it by its path beside the
   Outcome and the cases, and a builder of what a person sees builds to it.
   `skills/lem/stages/land.md`, the brief of each builder of that stage: its fixed lines gain
   `mockup: PATH`, the approved version's path from the line of `directions.md`, when the task has
   one (the ladder's pick on question 11, decision 11 of the record); and
   `skills/lem/prompts/landing.md`, the standing text of every job of the landing (the owner's
   repair at the merge, a review's findings, a gap, a check, the polish pass): a job that changes
   what a person sees builds to the mockup its brief names.
   `skills/lem/prompts/merge.md`: the approved mockup is what the owner saw before the build,
   beside the sketch, never a picture of the change; `src/lem/app/landing/merge_facts.py`,
   `TASK_FILES`, gains `("directions", "directions.md")`, so the merge agent's facts give the file
   whose line names it. `skills/lem/prompts/writing.md`, "A sketch":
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
   lives in the thread and shows over the session. Path A, the one this plan builds: the thread
   itself, at the Mac and on the phone, when task 1 (c) shows it runs the attached version's
   scripts and takes a note on it. Path B, an annotate review of the version over the session,
   is no second view of an Inbox question: two live answer places race (a "cancel the task" from
   the phone before the Mac's "it is right"; `app/asks/took_page.py:took` takes a page's end
   directly, and `model/asks/answering.py:answered_one` keeps the first answer on record). So path
   B would be an ask placed in the session, as the criteria's are, moved once to the Inbox when he
   is away (`model/asks/moved.py`), which keeps one place but departs from criterion 4's "put in
   the task's Inbox thread" at the Mac and from his direction "also on the phone": only the
   breaker takes it to him (task 1). Rests on `docs/rulings/rulings.md`, "A question of a task
   has one place", and the ask's `at_mac`.
2. **A version is no explainer page, and `directions.md` names the approved one.** A new kind in
   `KINDS` is a new form that the release before does not parse. A file at the folder's top is
   kept only by a document the cleanup reads for paths (`app/retention/named.py:documents_of`:
   `report.md`, `merge-review.md`, the investigation's), and `task.md` is none of them, at
   v0.4.33 and now; so the cleanup gets one new reader, of the line of `directions.md` (the rules
   two tasks share). His "it is right" is a pick of his, and `directions.md` is where his picks
   go, the file a split carries to each part and a resume carries to the new task; it joins
   `permitted.COMMON`, since the cut of a quiet task runs again at each prune (the ladder's pick on
   question 2, decision 10 of the record). Rests on `interview.md`, step 3,
   `split_files.CARRIED`, `resume_reads.NOTES` and criterion 7.
3. **Criterion 5's words follow pick 5a.** His Approve took Lem's pick 5a ("cancel the task", not
   "drop it", in the sentence and in step 4), and the approved text still said "drop it". The
   lead recorded the change with `lem decisions criterion` (decision 6 of the record), so the pull request lists it.
4. **Pick 3a is no change of a criterion.** Criterion 3 says what Lem does when made-up data
   cannot show the outcome; pick 3a says Lem then asks no mockup question first. Logged as
   decision 7 of the record; decisions 2 and 5 are its decisions 8 and 9.
5. **The lead's brief gets one relative line at "it is right".** `brief.md` is written before
   the interview (`stages/new.md`, step 6), so the mockup round adds `mockup: mockup-N.html` to it,
   as criterion 8 asks of the lead's brief. A resume keeps that line as it is and rewrites only
   the task's own lines (`app/tasks/carry.py:rebriefed`, `goes_on.placed`), and the name is
   relative, so it names the version the resume carries into the new task's folder; an absolute
   path would name the dropped task's. The ladder's pick on question 10 (decision 13 of the
   record), which replaces the record's decision 9.

## His answer on a version, way by way

The repair after round 5 of the landing (the owner's Repair, `repair-5.md` of the task): rounds 3,
4 and 5 each found one more path where his words on a version were lost or read as the wrong
answer, since each path read his words on its own. One rule now holds for every way, and this
table is its check. It changes no criterion's words.

**The rule.** Lem's code records an answer on a version by itself only from his pick in the
Inbox's own record of its question: "It is right" or "Cancel the task", or "Change it" when his
words came with it (in the answer's box, or in the reply that sent it). His words on the version
go beside the pick as its note, each once, in the order the Inbox took them. His words with no
pick, or after his bare "Change it" or his skip, decide nothing by themselves: Lem's code cannot
tell that "looks good" means "It is right". The session reads them, and takes them with the
option they plainly pick (`--pick LABEL`), with "Change it" when they pick none (his notes), or
with no answer when they ask a question back, which the session answers, or say "change it" with
nothing to change, for which the session asks his notes (`--no-answer` for words in the Inbox,
nothing to run for words typed here). His words after Lem took the version's answer
are notes on the next version, and the put of the next version waits for them.

The outcomes, by their letters in the table:

- **P**, his pick: recorded with his words beside it. `lem ask took --inbox` (`took_version.py`).
- **S**, the session's read: Lem records nothing, and `took` gives his words in `unread` with
  the line `lem ask took SLUG --inbox REPLY --question ASK/1 --pick LABEL` or `--no-answer`; his
  replies stay unhandled until that take, so `lem ask show` lists them.
- **T**, typed here: `lem ask took SLUG --typed "HIS WORDS" --question ASK/1`, as they are for his
  notes ("Change it" with them), or with `--pick LABEL` when they plainly pick an option; his words
  stay the proof of his word and are the note. Nothing is run for a question back.
- **R**, no answer yet: his bare "Change it", or his skip, records nothing; `took` tells the
  session (`unread`), which asks him in one line for his notes. His later words are S in the
  Inbox and T typed here, and the typed take keeps the Inbox reply of that pick, with no
  withdrawal, since the Inbox closed the question at it.
- **N**, words after the answer: the version's ask no longer waits, so his words are notes on the
  next version (for the criteria after "It is right"; in the drop's line after "Cancel the task").
  From the Inbox: the reply is listed for that version (`late_listed.version_words`), wakes the
  session, and the take records nothing, gives them in `took.notes` and hands the reply. Typed
  here: the take says the answer on record ("answered before") and records nothing. The session
  writes them into `interview-notes.md`; his plain "Cancel the task" among them is his drop.
- **W**, his Inbox words come first: a typed take is refused (`inbox-answer-first`) while the
  Inbox holds his sent answer or a reply with his words that no take read; its fix takes those
  first, then the typed take is N.
- **0**: nothing to take; the version still waits.

| Way | 1 note | 2 "it is right" words | 3 "cancel" words | 4 pick and a note against it | 5 second note | 6 bare "Change it" | 7 question back | 8 skip or empty |
|---|---|---|---|---|---|---|---|---|
| A page over the session | as B-D | as B-D | as B-D | as B-D | as B-D | as B-D | as B-D | as B-D |
| B Inbox pick | S | P (picked), S (words) | P (picked), S (words) | P | P (before the take), N (after) | R | P (with a pick), S (none) | R (skip) |
| C Inbox reply, no pick | S | S | S | S | S (both, in order), N (after) | S, `--no-answer`, and he is asked for his notes | S | 0 |
| D feedback on the file | S | S | S | P (pick in that reply) | S (both, in order), N (after) | S | S | 0 |
| E reply after the answer | N | N | N | N | N | N | N | 0 |
| F typed here | T | T | T | T | N | refused `mockup-notes` | nothing | nothing |
| G typed after his bare "Change it" | T | T | T | T | N | refused `mockup-notes` | nothing | nothing |
| H moved from the session | cannot occur | | | | | | | |
| I on an old version's card | S (on the version that waits) | S | S | cannot occur (pick) | S | cannot occur | S | cannot occur |
| J two ways at once | W | W | W | W | W | W | W | W |

Cells that cannot occur, each in one line:

- **A**: a version's ask is a page, so it is placed in the Inbox (`place.ask_place_of`), and
  `lem ask page` shows its thread over the session (`thread_page.py`): a click there is an Inbox
  answer, rows B to D, and no annotate page of a version is ever read (`page_took.py`).
- **H**: a move carries only the open questions of asks placed in the session
  (`model/asks/moved.py`), and a version's ask is placed in the Inbox from its put; away from the
  Mac he answers the same thread, rows B to E.
- **I**, a pick, a bare "Change it" or a skip on an old card: the Inbox takes no answer on a
  question it closed at his send or that Lem withdrew. While a withdrawal is still due, his pick
  there is a late answer, which records nothing and says the answer on record (`late.py`).
- **E8**: the card is closed at the answer, so no skip; an empty reply holds no words and is not
  listed.

What each outcome gives on each check:

| Check | P | S | T | R | N | W |
|---|---|---|---|---|---|---|
| the answer Lem records | his pick | the session's `--pick`, or none | the session's read | none | none (the first stands) | the Inbox's first |
| every note reaches the next version, in order, none twice | the answer's note, in the order the Inbox took his replies | folded into the note of the `--pick` take; kept in his unhandled replies until then | the note is his words | his later words, S or T | `took.notes` once; the reply is handled | as the Inbox's, then N |
| the old card closes | the Inbox closed it at his send | withdrawn at the `--pick` take when the Inbox holds it open | withdrawn, or none owed after R | closed at his send | closed before | as the Inbox's |
| the session wakes | the ask waits (`late_listed.owed`) | the ask waits | it is typed here | the ask waits | `version_words` lists the reply | the ask waits |
| "it is right" goes on with the last version | step 4 names the answered ask's `mockup`, which `lem ask show` lists | after the take, as P | as P | no | names the version already approved | as P |
| "cancel the task" ends the task | step 4's drop | after the take, as P | as P | no | his plain "cancel" among the notes is his drop | as P |
| a hand-over keeps the notes | `lem ask show` lists the answer and its note (step 1) | `lem ask show` lists his replies | as P | the reply stays listed | the reply stays listed until the take | as the Inbox's |

The put of the next version (`lem ask put --mockup`) is refused while the version before still
waits (`mockup-waits`), or while a reply of his with his words after it was listed for it and no
take read it (`mockup-reply-unread`, row E): its fix takes that reply, writes his words into
`interview-notes.md` and the next version, then puts again (`stages/mockup.md`, step 2).

The unit cases, one or more for each row of a way that occurs, in `tests/unit/asks/test_mockup_end.py`:
B (a pick with a note against it; a bare "Change it", then words in a reply; a skip, then typed
notes), C (words with no pick: the session's read, `--pick` and `--no-answer`), D (the feedback on
the file), E (the gap: the put refused, then passes, with the reply's words in the notes), F (typed
words with `--pick`), G (typed words after a bare "Change it" with `--pick`), I (a reply on the old
version's file counts for the version that waits alone), J (an Inbox pick, then the typed line),
and the hand-over (`lem ask show` lists the answer and its note). Row A's cells are rows B to D's.

## What it will not verify

- A whole interview with a mockup round on a real task: the stage files' test is a real task
  (`AGENTS.md`, "Checks").
- His phone beyond task 1 (c), which runs on a private Inbox at the phone widths: the Inbox's own
  drawing of an attachment on his phone is Plannotator's.
- The release before's cleanup of a task this release wrote: it keeps no approved version (the
  known limit under the rules two tasks share).

## Plan talk

Who argued the plan:

- the reviewer: Codex, seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`; its status line
  showed "GPT 6.3 Astra high". Another family than the defender's.
- the defender: Claude Code, Opus 5.5, high (its status line).

Four turns: the reviewer's list, the defender's repairs (commit `04bef806a`), the reviewer's
answers, the defender's close. Both say-back paragraphs agreed with the criteria and the code: no
question 1.

The list, as the reviewer gave it:

2. **The approved file does not survive the cleanup** (decision 2, task 4): `task.md` is no
   document the cleanup reads for paths (`app/retention/named.py:documents_of`). Repaired at
   `04bef806a` (decision 2 changed: a line of `directions.md` names the approved version, and the
   cleanup reads it). Held again: `directions.md` is not in `permitted.COMMON`, so the first cut
   removes it and the next cut of the quiet task removes the version (`app/retention/run.py:pruned`,
   `chosen.py:due`). A design choice: the ladder's pick is under "Decisions after the talk".
3. **Path B gives two live answer places** (decision 1), against "A question of a task has one
   place". Settled at `04bef806a`: path A is the one path built; path B only through the breaker
   (`app/asks/page.py:page` sends `at_mac` to `thread_until_end`). Settled by the two, not checked
   by the review.
4. **Task 1 called a failure of (a) final** (task 1). Repaired at `04bef806a`: the real review
   forms with the question document (`page_made.annotated`), and what each result decides. Held
   again: the chart of "How it works" and task 3's case still say the explainer comes first, and
   `stages/build.md`, step 2, puts the chart and the cases above the prose. A design choice: the
   ladder's pick is below.
5. **A note alone on a version ends no ask** (tasks 2 and 5): `page_read.read_page` gives
   `NO_PART`, and an Inbox note with no pick leaves the question open. Repaired at `04bef806a`: a
   version's end has its own reading, a note with no pick = "Change it". Held again, a layer
   over decision 1: path A ends through `page.thread_paged` with no page feedback; a reply read
   as "Change it" from the Inbox owes no withdrawal (`answer_owes.withdrawal_of`); a "Change it"
   with no note closes the ask with nothing to change. A design choice: the ladder's pick is below.
6. **A brainstorm's "no pick" or a restart skips the round** (task 5, `stages/brainstorm.md`
   steps 1 and 6). Settled at `04bef806a`: the round sits at the one entry of the questions on
   the thing. Settled by the two, not checked by the review.
7. **The owner's "standard" on the fast track** (`stages/correct.md`). Settled at `04bef806a`: no
   mockup question after either move. Settled by the two, not checked by the review.
8. **Nothing carries the mockup and his notes into the criteria** (`stages/interview.md`, step
   4). Settled at `04bef806a`: his notes go to `interview-notes.md`, and step 4 writes from them
   and the approved version. Settled by the two, not checked by the review.
9. **A split part's path** (task 4, `split_files.copied`, `merge_facts.TASK_FILES`). Settled at
   `04bef806a`: the split copies the version beside `directions.md`, and the merge facts give
   `directions.md`. Settled by the two, not checked by the review.
10. **A resume under a new slug** (decision 5, `carry.rebriefed`). Repaired at `04bef806a`
    (decision 5 reversed: no brief line; a resume carries the versions). Held again: criterion 8
    names the lead's brief by the path; a relative line survives `rebriefed`;
    `carry.read_whole` does not read `resume_reads.read`; keeping every version of a dropped task
    goes against pick 7a. A design choice: the ladder's pick is below.
11. **The owner's repair at the merge gets no path** (task 6, `stages/land.md`, the brief of
    each builder of the landing). Repaired at `04bef806a` (`prompts/landing.md` names the
    mockup). Held again: criterion 8 names each builder's brief, and the landing's brief is its
    fixed lines. A design choice: the ladder's pick is below.
12. **Task 1's test thread on the owner's Inbox** pushes to his phone. Settled at `04bef806a`: a
    private Inbox (`tests/contract/plannotator_program.py:Program.inbox`). Settled by the two,
    not checked by the review.

Mechanisms the repairs added, with the decision each sits on and the reviewer's word:

- the cleanup's reader of the line of `directions.md` (question 2): sits on decision 2, his "it
  is right" as a pick (`stages/interview.md`, step 3); the question held again.
- the reading of a version's end (question 5): sits on criterion 5; held again, layer over
  decision 1.
- the split's copy of the approved version (question 9): sits on Lem's read "the parts of a split
  feature get the approved mockup in their briefs", which his Approve took (`directions.md`);
  closed, at the cause.
- the resume's carry of the versions (question 10): held again.
- the standing text of the landing's jobs (question 11): sits on criterion 8; held again.

Raised after the first turn, not argued: none. Additions refused as unpriced: none.

What changed in the plan, by task: the rules two tasks share (the approved version named by
`directions.md`, its three readers, the known limit of the release before's cleanup); task 1 (the
review forms, the private Inbox, what each result decides); task 2 (path A only, the reading of
a version's end and its unit case); task 3 (the order task 1 (b) proved); task 4 (the cleanup's
reader, the split's copy, the resume's carry, the cases from a folder on disk); task 5 (the round
at the entry of the questions on the thing, no question after a fast-track move, step 4 from the
mockup and his notes, `brainstorm.md` and the brief line out); task 6 (`prompts/landing.md`,
`merge_facts.TASK_FILES`); decisions 1, 2 and 5; criterion 5's test line.

Decisions after the talk: the five design choices climbed the ladder (`stages/ladder.md`), and
the gate settled each, `checkable` by an approved criterion and the code (decisions 10 to 14 of
the record, `lem decisions list clickable-mockup-before-the-yes`):

- question 2, decision 10: `directions.md` joins `permitted.COMMON`, so the line names the
  approved version at every cut (criterion 7). The rules two tasks share, task 4.
- question 4, decision 12: the chart of "How it works" and task 3's case name the order task 1
  (b) proved (`stages/build.md`, step 2, puts the chart above the prose).
- question 5, decision 14: notes with no pick read as "Change it"; "Change it" with no note is no
  answer; Lem withdraws the version's Inbox question when the Inbox left it open, which task 1
  (c) checks on the private Inbox (criterion 5). Tasks 1 and 2.
- question 10, decision 13: `brief.md` gets the relative line `mockup: mockup-N.html`, and a
  resume carries only the approved version (criterion 8, pick 7a). Decision 5, tasks 4 and 5.
- question 11, decision 11: the fixed brief of `stages/land.md` gains `mockup: PATH` (criterion
  8). Task 6.
