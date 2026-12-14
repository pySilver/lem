# Start again with what was learned

careful: yes, because the owner called the task careful on 2026-12-14, and it reaches four of his topics: the start again makes a tag and removes a task's worktree and branch and closes its pull request ("Lem changes a developer's repository without his word"); it ends one task and opens another from its files ("A task's record is lost or wrong"); it acts only on his word, which today a drop does not prove ("A decision that is the owner's is taken without him"); and Lem 0.4.33 must still read the breaker's question and both records this release writes (Lem's two-release rule).

## Acceptance criteria

Size: full, because it adds an answer to the breaker, a word of the owner, a tag, a file and a new task made from an old one, across the breaker, the drop, the resume and the interview.

1. When Lem stops a task to ask me "Help, Start again or Drop?", it starts the task over only after I pick Start again in my Inbox or type "Start again." in the task's session, keeps my answer on record, and refuses and changes nothing when I have not said it.
   1. Breaker 1 of `gift-note-export` waits for the owner.
   2. He picks Start again in his Inbox, or types "Start again." in the task's session.
   3. Lem starts the task again, with his reply or his sentence on record as the proof.
   4. A start again with no proof of his word is refused, and the task stays as it was.
2. You can type "start it again" in a task's session at any point until its pull request is merged; if the task has already finished (merged, answered or dropped), Lem tells you to open a new task with `/lem new` instead.
3. A start again keeps the old branch's tip under a tag on this Mac, then removes the old branch and its worktree: the 6 commits of `feat/gift-note-export` stay reachable from a tag that `git tag --list` shows, whose name is no release tag (`vX.Y.Z`), and Lem pushes nothing for it.
4. When the old worktree has changes that are not committed, or new files git does not track yet, a start again is refused with the list of those files (for example `notes.txt`), and the task, its branch and its worktree stay exactly as they were.
5. A start again closes the old task's open pull request on GitHub with a comment that names the new task: pull request 412 of `gift-note-export` is closed with the line that the work goes on in `gift-note-export-2`.
6. The old task ends `dropped` with a state line that names the new task, and keeps its decisions and its approved criteria: `lem task show gift-note-export` gives `dropped` and the line "started again as gift-note-export-2", and its decisions list is as before.
7. The new task has the same ask, a record that names the old task, and a worktree from the base with no commit of the old branch: `gift-note-export-2` opens in `shaping` from `main`, and `git log main..feat/gift-note-export-2` shows no commit of the old branch.
8. The new task's directory holds `learned.md`, a short file of what the first attempt tried, what stopped it and what still holds, written from the old task's files, with or without a breaker.
   1. With a breaker, Lem writes it from the old task's `handoff.md` and `breaker-1.md`.
   2. Without a breaker, from its `talk.md`, `criteria.md`, its plan and its decisions, and `handoff.md` when there is one.
   3. A file the old task does not have is left out, and `learned.md` names it as missing.
9. The new task's interview reads `learned.md` before its first question and puts the old task's approved criteria to the owner as the proposal: he changes only criterion 2 of the three, and approves the set.
10. Lem 0.4.33, the release before this one, can still read everything this release writes: the stop-and-ask question with its new "Start again" answer, the old task's record and the new task's record.

## How it works

One command of the app, `lem task again SLUG`, does the whole start again under the old task's step lock, as the drop does. A session's own `git tag` is refused in a task's session (`src/lem/hooks/reach_refs.py`), so the tag comes from the app.

```mermaid
flowchart TD
  A["He says start again"] --> B{"A breaker waits?"}
  B -->|"yes"| C["His pick or his sentence after the stop is the proof"]
  B -->|"no"| D["Lem puts the start again to him first"]
  D --> E["His answer after that question is the proof"]
  C --> F{"Proof holds, task not ended, nothing in the way?"}
  E --> F
  F -->|"no"| G["Lem refuses: the task, its branch and its worktree stay as they were"]
  F -->|"yes"| H["Its checks stop, and the refusals run again under its step lock"]
  H --> I["learned.md is written, a tag keeps the old tip"]
  I --> J["In one write: the old task ends dropped, the new task opens with his word"]
  J --> K["The new task gets learned.md and a worktree from the base"]
  K --> L{"Pull request open?"}
  L -->|"yes"| M["Lem closes it with a comment that names the new task"]
  L -->|"no"| N["The old worktree and branch go"]
  M --> N
  N --> O["Its interview proposes the old criteria"]
```

The steps run in this order:

1. **The refusals, with nothing written and no check stopped** (questions 3, 4 and 5 of the plan talk): no proof of his word, or a typed sentence that does not say start again (criterion 1; task 3); the task ended, with the line that names `/lem new` (criterion 2); a feature with parts that have not ended; a merge the forge accepted and has not done (`MergeAccepted` on the landing record, `src/lem/records/landing/merge.py`: a merge queue or auto-merge could merge the request after any later look); its branch is the base or in `branch.protected` (`invariants.protected(branch, rules, "deletes")`, as `clean.decide` checks it first); a worktree with changes or untracked files, named one by one (criterion 4); a worktree in use, or registered elsewhere, with the cleanup's own lines (`Facts.held` in `src/lem/model/landing/clean.py`); a probe of the task that stands; a tag of that name at another commit. A refusal of step 1 or 2 in a run whose proof held spends that proof (question 9): it writes the again's ask anew into `again.json` in the old task's directory, as `--ask` does (task 3), and nothing else, so only a word of his after that refusal proves the next run. The task's record, its branch and its worktree stay as they were (criterion 4).
2. **The old task's checks stop, as the drop stops them, and the old task's step lock is taken** (`stop_checks`, then `steps.waited`, as `drop.dropped` takes them). Under the lock the record is read again, the refusals that the record and the forge answer run again, and the drop's `merged_refusal` (`src/lem/app/tasks/drop.py`) reads the forge once more.
3. **The new slug and the base** (question 13): `resumes.next_slug` (`gift-note-export-2`), and the fetch outside the workspace lock, as every resume takes it (`resume_claim.prepared`, `heads.fetched`): origin's base after a fetch; when the fetch fails, the local base, and the fetch's line goes into what the command prints.
4. **`learned.md`**, into the old task's directory, while its worktree still holds its plan (criterion 8).
5. **The tag `lem/again/OLD-SLUG`** on the old branch's tip (criterion 3). Steps 4 and 5 change no record, and a run again does each of them again with the same result.
6. **One hold of the workspace lock** (`workspace.claimed`; questions 6, 7 and 12), in this order: the new branch reserved with git's create-only operation (`heads.fresh`, which refuses a branch that origin or this checkout has; a refusal here leaves the old task as it was, with `learned.md` and the tag beside it); the old task's drop, under the step lock it holds, with the line `started again as NEW-SLUG` (criterion 6: its decisions and criteria are not touched); the new task published (criterion 7) with his word as its first decision (decision 1); and each queued task whose `after` names the old task gets the new one in its place (decision 13). From this write on, `went_on_in` names the new task, so a `lem task resume OLD-SLUG` is refused, and the proof of the run is on the new task's record.
7. **The new task's files and worktree** (question 8): the old notes and `learned.md` carried into its directory (`goes_on.placed`), and its worktree on the reserved branch (`worktree.made`).
8. **The close of the old task's open pull request**, with its comment (criterion 5; question 14): the request the landing record names, or, when it names none but the branch was pushed (`landing.pushed`), the open request whose head is the old branch, found with the forge's `find_pulls`. The old task is `dropped` already, so the board server's `lem land merged` that sees the close finds an ended task.
9. **The removal of the old worktree, then of the old branch** at the tip the tag holds (criterion 3).

A run cut off after step 6 leaves the old task `dropped` with the line `started again as NEW-SLUG` and the new task on record, whose `resumed_from` names the old one. The same command run again on the old task takes that case before the refusal of an ended task: it takes the proof from the new task's first decision, and does each of steps 7 to 9 that is not done (a file that is there is written again, a worktree that is there stays, a closed request stays closed, a removed worktree or branch is not removed again). A run cut off before step 6 changed no record: the run again starts at step 1, with the proof and the refusals of step 1.

## Tasks

1. **The ports the start again needs.** Serves criteria 3, 4 and 5. Tests after: the shape of each port decides where its contract case goes.
   - Git: a tag at a commit (refused when the name holds another commit, nothing when it holds that one), and the names of the files with changes or untracked in a worktree (`src/lem/adapters/git_cli_facts.py` keeps only a yes or no today). The branch's delete with its expected tip and the worktree's removal exist (`branch_delete`, `worktree_remove` in `src/lem/ports/git.py`).
   - Forge: the close of a pull request with a comment of text only (`comment` in `src/lem/ports/forge.py` takes a picture today), in `src/lem/adapters/forge_gh_pulls.py` or `forge_gh_comments.py`, and the fake forge of `tests/fakes/`.
   - Files: `src/lem/ports/git.py`, `src/lem/ports/forge.py`, the adapters `git_cli_*.py` and `forge_gh_*.py`, `tests/fakes/`.
2. **`learned.md` from the old task's files.** Serves criterion 8. Tests after: criterion 8 reaches no topic, so it takes no test unless the tester finds one.
   - A model function that takes the texts it finds and gives the file, each part from named parts of its inputs (question 17):
     - **What he asked for**: the first sentence of each of the owner's turns of `talk.md` (its `## The owner, DATE` headings), and the ask.
     - **What the first attempt tried**: the plan's `## Tasks`, and `handoff.md`'s `## Settled`.
     - **What stopped it**: his whole message that proved the start again (`OwnerWord.message`, which holds his reason in his words, with or without a breaker), each `breaker-N.md` whatever its number (its stop line and its options), and `handoff.md`'s `## Open` and `## Failed`.
     - **The criteria to propose** (question 15): the newest approval's criteria, with each change that a decision of the owner's made (a `CriterionChanged` whose `decision` names a `Taken` by the owner) applied in order.
     - **Changed in the build, not by him**: each change by the lead or the personas after that approval (`CriterionChanged.by`), with its criterion, its old and new text and its why, which the interview asks about one by one.
     - **Missing**: a line that names each file it looked for and did not find.
     It takes named parts of each file, never a whole file: the whole files go with it into the new task's directory (`carry.taken`).
   - The app part reads `talk.md`, `criteria.md`, `handoff.md`, the breakers and the record's decisions and approvals from the task directory, the plan from the old worktree (`plan_of` in `src/lem/app/criteria/where.py`), and his word that the act checked, and writes `learned.md` into the old task's directory.
   - Files: a new `src/lem/model/task/learned.py`, a new `src/lem/app/tasks/learned.py`, `src/lem/model/task/resume_reads.py` (`learned.md` among the notes it carries).
3. **`lem task again SLUG`, the act.** Serves criteria 1 to 7. Tests first: each refusal and each end state is written in the criteria, and a red case tells the builder what to make.
   - The command takes `--typed SENTENCE` or `--reply ID`, and `--ask`. The act's moment is the newest of the breaker's stop, when one waits, and the newest ask of the again in `again.json` (question 9). With a breaker that waits, the act is the breaker's (`Act(kind="breaker")`, its pick the Start again label; `src/lem/app/decisions/owner_word.py`). With none, `--ask` puts the start again to him first, with what it does to this task ("its branch goes under the tag `lem/again/SLUG`, its worktree goes, pull request 412 closes"), and only his answer after that ask proves it. A sentence he typed before the moment Lem put it to him proves nothing.
   - The again's own ask (question 11): `--ask` places its line by its own rule, never through `place.talk_asked`, since it answers his own word: a line in the task's session when his word came typed there, else a question with the one choice Start again in the task's Inbox thread; no refusal for a task that runs without him (`alone.unasked`) or for questions a move took to his Inbox (`moved_line.asked_anew`). It writes its receipt into `again.json` in the task's directory, a file of the again's own that no record names and no older release reads: the moment, and for the Inbox the message that a `--reply` answers (the `Put` that `word_reply.replied_word` needs). A refusal of step 1 or 2 in a run whose proof held writes a new receipt the same way.
   - A typed proof says start again (question 2): `word_typed.typed_word` proves that he typed the sentence after the moment, and reads no meaning, so `lem task again` takes a typed sentence only when, folded as `model/owner/sentences.py` folds one, it holds "start again", "start it again", "start over" or "start it over"; "No." is refused with what it searched, and nothing changes. A reply proves only his pick of Start again on Lem's question (`word_reply.choice` with the act's pick).
   - The steps of "How it works", in that order: the refusals of step 1 with no check stopped and no lock taken, then the old task's checks stopped as the drop stops them and its step lock (`steps.waited`, as `drop.dropped` takes it), under which steps 2 to 9 run (question 5).
   - The new task: same ask, `resumed_from` the old slug, `shaping`, a branch `TYPE/NEW` and a worktree from the base as every resume cuts one (step 3), the old task's `owner_careful`, `plan_only`, `owner_review`, `order` and `after` carried, and a `Taken` decision `--by owner` with his proof: "the owner started OLD again". A part of a feature rejoins its feature (`feature.rejoined`).
   - The queued tasks (question 12): in the write of step 6, each queued task whose `after` names the old task gets the new one in its place, under its own lock, so that no `after` names the dropped task: the read that takes a task out of its queue (`read.removal_refusal`) then finds no dropped name to refuse, and a session of an autonomous task never sees the old one dropped with no successor (`behind.session_refusal`).
   - The run again that finishes a cut-off start again (step 6 done), as "How it works" says under its steps.
   - `lem task show SLUG` gives the newest state line beside the first line (`src/lem/app/tasks/listing.py`, `shown`), a key of the output and no key of the record.
   - What it prints: the new slug, the tag, the closed pull request, and its `next`, `lem session open NEW --why owner`.
   - Files: a new `src/lem/app/tasks/again.py` (and a second module when the wemake member limit needs one), `src/lem/cli/task/` (the command), `src/lem/app/tasks/goes_on.py`, `src/lem/app/tasks/resume_claim.py`, `src/lem/model/task/resumes.py`, `src/lem/app/tasks/listing.py`.
4. **His word only, and the breaker's three answers.** Serves criteria 1 and 10. Tests after: the guard's patterns and the record's form decide the cases.
   - `lem task again` is a command in the owner's name in any form: `ANY_FORM` in `src/lem/hooks/reach_owner.py` and its text match, and the same pattern in `hooks/run`, so that no agent the session starts runs it.
   - The breaker's question: `OPTIONS` of `src/lem/model/task/breaker_question.py` gets `again` between `help` and `drop`, and its text "help, start again or drop the task?"; `body.CHOICES["breaker"]` and `body.BREAKER` in `src/lem/addons/inbox/body.py` ("Help, Start again or Drop?", with the choice "Start again — the task starts over from the base, with what it learned"); a breaker with options asks "A, B, Start again or Drop?" (`src/lem/addons/inbox/breaker_ask.py`); the board's breaker card names the third way (`src/lem/board/views/panel/breaker_ways.py`), and so does the line above it, `BREAKER` of `src/lem/board/views/panel/now.py`, "read it, then help, start again or drop the task" (question 18).
   - His pick of Start again proves `lem task again SLUG --reply ID` and no `lem decisions log` (question 10): `decisions.owner_word.heard` refuses a decision on a breaker whose `--chose`, or whose reply's pick, is Start again, as it refuses Help, with the fix `lem task again SLUG` and the same proof; so the hold is never cleared by a logged decision while the old build would go on.
   - Criterion 10 (question 16): a contract case of the form of `tests/contract/test_split_read_by_release.py`, through `tests/unit/store/before_tree.py`, which runs the code of the tag `BEFORE` names on what this release writes: the stored question with three options, the dropped task's record and the new task's. `BEFORE` says `0.4.32` on the base; the release of this work moves it to `0.4.33` at step 2 of "A release" (AGENTS.md), whose release level runs the case again on the tag that criterion 10 names. The records of `tests/unit/store/records/` go the other way (this release reads the release before) and are not this case.
   - The guard tests that pin "help or drop" (`tests/unit/task/test_parked_record.py`, `test_criterion_8_*`) change with the rule: when `docs/rulings/history.md` names one, its line names the replacement.
   - Files: the files named above, `src/lem/app/decisions/owner_word.py`, `tests/unit/owner/word_world.py`, `tests/unit/addons/outside/breaker-20.md` where a case reads the prompt, a new contract case under `tests/contract/`.
5. **The stages.** Serves criteria 2 and 9. Tests after: a stage file has no test; its test is a real task.
   - A new `skills/lem/stages/again.md`: his word ("start it again", "start over", his pick of Start again in the Inbox), the ask first when no breaker waits, the command with his proof, the session that opens the new task's session with the `next` it printed and closes itself (`--why owner --when-unselected`), and his line: where the work goes on, the tag, the closed pull request. A refusal for uncommitted files is said with its list, and he says it again after he commits or removes them: the refusal wrote a new ask of the again (`again.json`), so his word before it proves nothing, and the session puts the start again to him once more where his word came from (question 9).
   - `skills/lem/commands.md`: the row and his plain words that reach `again.md`; `skills/lem/stages/breaker.md`, "After it": three answers; `skills/lem/stages/correct.md`, the drop as one of his three answers to a breaker; `skills/lem/SKILL.md`, the hold `breaker` "waits for his help, his start again or his drop"; `skills/lem/stages/park.md`, the line "a breaker that comes back offers his help and drop only"; `skills/lem/templates/breaker.md`, the line "Help with the choice below, or `/lem drop SLUG`", which names Start again beside them (question 18).
   - `skills/lem/stages/new.md`, "A request a resume made": a task with `learned.md` reads it before the first question, shows him two or three of its lines, puts the criteria of `learned.md`'s part "The criteria to propose" to him as the proposal in place of the old `criteria.md` (the newest approval with the changes his own decisions made; not `lem criteria approved OLD` alone, which leaves those out), asks about each change of its part "Changed in the build, not by him" one by one, and asks only what `learned.md` leaves open (question 15); with no approved criteria, the interview runs as for a new request, `learned.md` first; its branch is the new one from the base.
   - Files: the stage files named.
6. **The documents.** Serves no criterion. The writer takes it.
   - `docs/when-lem-needs-you.md`, "The circuit breaker": it names Help and Drop only; Start again goes beside them, with what stays (the tag) and what goes (the worktree, the branch, the open pull request). `docs/index.md`, the commands table, when it lists the answers.
   - `docs/rulings/rulings.md`: his ruling of 2026-12-14 as one bullet under "A decision without him: the ladder, the experts and the breaker": a breaker asks help, start again or drop, and his start again ends the task and opens it anew from the base with what it learned.

## Plan talk

**Who argued the plan.** The reviewer: Codex, `gpt-6.3-astra` at `high` (its status line: "GPT 6.3 Astra high"), the seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`; one reviewer sat, with no stand-in. The defender: Claude Code, Opus 5.5 at high (its status line: "Opus 5.5 high"). The talk had 4 turns; its turns are in the task directory's `talk-turns.md`.

**The say-back** agreed with the criteria and with the code: no question 1.

**The list**, 17 questions, numbered as the reviewer gave them. Each was repaired in commit ff57908bf. Five settled; twelve closed as design choices, which `stages/plan.md`, step 5, takes after the talk.

| # | The question | How it ended |
|---|---|---|
| 2 | A typed "No." proves the start again: `word_typed` reads no meaning | Design choice. Repair: a phrase check on the typed sentence. Hold: "Do not start again." and "Start again?" pass it, and card 2b's "Yes." after the ask fails it. |
| 3 | A queued merge on GitHub completes after the merged check | Design choice. Repair: refuse while `MergeAccepted` is on record. Hold: a `MergeIntent` with a lost reply passes, and a refusal while queued narrows criterion 2. |
| 4 | A branch in `branch.protected` is deleted | Settled: `invariants.protected` refuses first, as `clean.decide`; layer over step 9's deletion, cited to `clean.decide` and `directions.md`. Settled by the two, not checked by the review. |
| 5 | Checks are stopped before a refusal | Settled at the cause: the refusals of step 1 run before `stop_checks`. Settled by the two, not checked by the review. |
| 6 | A cut-off run cannot finish: the drop withdraws the Inbox question | Design choice. Repair: one hold of the workspace lock drops the old task and publishes the new one with his word. Hold: those are two writes, and the reserved branch blocks its own retry. |
| 7 | A branch on origin with the new name is found after the drop | Design choice, the decision of 6. Repair: `heads.fresh` first in that hold. Hold: a failed fetch skips the remote check. |
| 8 | A cut after the publish leaves no `learned.md` and no worktree | Design choice, the decision of 6. Repair: the run again does steps 7 to 9. Hold: a run again can overwrite the new interview's `criteria.md`. |
| 9 | A proof before a refusal for `notes.txt` proves a later run | Settled: a refusal after a valid proof writes a new ask receipt into `again.json`; layer over decision 2, cited to card 2b and `SKILL.md`, "His word carries its proof". Settled by the two, not checked by the review. |
| 10 | `lem decisions log --chose "Start again"` clears the breaker and the build goes on | Settled: `decisions.owner_word.heard` refuses that pick as it refuses Help; layer over the breaker's decision path, cited to criterion 1. Settled by the two, not checked by the review. |
| 11 | The ask with no breaker is refused in an autonomous task or with moved questions | Design choice, the decision of 9. Repair: the again's own ask, placed by its own rule. Hold: the one-place ruling puts a question outside a talk in the Inbox. |
| 12 | A queued task waits past a dropped task, or decides it alone | Design choice. Repair: the new task takes the old one's place in each `after`, in the write of step 6. Hold: `app/sessions/queued.py` reads with no workspace lock, and recovery from step 7 skips the `after` edits. |
| 13 | A failed fetch cuts the branch from the local base, not origin's | Settled at the cause: decision 6 names both results of `heads.fetched` (card 7a: "the current tip of main"). Settled by the two, not checked by the review. |
| 14 | An open request with no number on record stays open | Design choice. Repair: find it with `find_pulls` by its head. Hold: that can match a request of another head than `landing.pushed`, which `propose.adopted` treats as foreign. |
| 15 | The proposal leaves out a change of criterion 2 after his Yes | Design choice. Repair: learned.md's "The criteria to propose" and "Changed in the build, not by him". Hold: `change_ask` writes his change before his Yes, numbers move after an insertion, and a change through a decision can carry `by=None`. |
| 16 | 0.4.33 shows no third answer (card 10a) | Design choice. Repair: decision 14 names the views; a contract case through `tests/unit/store/before_tree.py`. Hold: 0.4.33's resend for a new session rebuilds the question through its own `breaker_ask.py`, with no Start again. |
| 17 | learned.md gives no part to `talk.md` | Design choice. Repair: each part of learned.md names its inputs, his proving message among them. Hold: a draft `criteria.md` with no approval feeds no part. |
| 18 | The board still says help or drop | Design choice. Repair: `panel/now.py` `BREAKER` and `templates/breaker.md`. Hold: `board/views/panel/answer.py` `breaker`, which `panel/waiting.py` and `criteria/breakers.py` read, still names two answers. |

**The mechanisms the repairs added**, each with the decision it sits on and the reviewer's word:

- The check that a typed sentence says start again (2): on criterion 1; held as a layer over task 3's typed proof.
- The refusal of a merge the forge accepted (3): on the order "drop before close"; held as a layer over it.
- The protected-branch refusal (4): on `clean.decide`; closed as a layer over step 9's deletion, with that cite.
- `again.json`, the again's own ask receipts (9, 11): on decision 2, cited to card 2b and `SKILL.md`; closed as a layer over decision 2, with that cite.
- The refusal of a Start again pick in `lem decisions log` (10): on criterion 1; closed as a layer over the breaker's decision path, with that cite.
- The lookup of an open request by its head (14): on criterion 5; held as a layer over step 8's close.

**Raised after the first turn, not argued:** none. **Additions refused as unpriced:** none.

**What changed in the plan**, by question: "How it works" (3, 4, 5, 6, 7, 8, 9, 13, 14: the refusals before the checks stop, the queued merge, the protected branch, one hold for the drop and the publish, the run again from step 7, the base as every resume cuts one, the request found by its head); task 2 (15, 17: the parts of learned.md and their inputs); task 3 (2, 5, 9, 11, 12: the typed check, the order, `again.json`, the again's own ask, the queued tasks); task 4 (10, 16, 18: the refusal in `lem decisions log`, the contract case, the board's line); task 5 (9, 15, 18: the stages); decisions 2, 6, 8, 13 and 14.

## The decisions of the plan

Each is logged with `--by lead`; the plan talk reads them as claims.

1. **His word is kept on the new task.** Criterion 1 keeps his answer on record and criterion 6 keeps the old task's decisions "as before": a decision on the old task would add a line there (`src/lem/model/decisions/log.py`), and a new kind of journal entry does not read in 0.4.33 (`src/lem/records/journal/entry.py`). So his proof is the new task's first decision, `Taken` by owner, which its pull request lists.
2. **With no breaker, Lem puts the start again to him first** (card 2b). The rule "his word from before does not count" (`SKILL.md`, "His word carries its proof") and the grilling's case: a "start it again" refused for `notes.txt` would else still prove a later start again he did not repeat. The cost is one answer, the one that also proves. The ask is the again's own, with its receipt in `again.json`, and a refusal after his proof held writes a new one, with or without a breaker (questions 9 and 11).
3. **The tag is `lem/again/OLD-SLUG`, and the copy of the branch on GitHub stays** (card 3a): Lem pushes nothing and deletes nothing on GitHub, and the name is no `vX.Y.Z`, which `scripts/release.py` reads.
4. **The refusal names the files for changes and untracked files; the other states of a worktree in use refuse with the cleanup's own lines** (card 4a).
5. **The closing comment says why and names the new task, its branch and the tag** (card 5a). The new pull request does not link back: its record names the old task.
6. **The new branch is cut from the current tip of the base at the start again** (card 7a), as every resume cuts one (`resume_claim.prepared`, `heads.fetched`): origin's base after a fetch, the local base when the fetch fails, with the fetch's line in what the command prints (question 13).
7. **`learned.md` is written in the old task's directory first, then carried into the new one; it reads each breaker document** (card 8a): the plan is in the old worktree, which step 9 removes.
8. **The new interview shows two or three lines of `learned.md`, proposes the old approved criteria with the changes his decisions made, asks about each change the build made without him, and asks only what it leaves open; his careful word, his stop after the plan, his "I review this one" and his order carry to the new task** (card 9a): each is his word on the same ask.
9. **A breaker with options asks "A, B, Start again or Drop?"** (card O1a).
10. **A task with no branch yet (in its shape) gets no tag and no removal, and the line says so** (card O2a): criterion 3 has no tip to keep there.
11. **With no approved criteria, the new interview runs as for a new request, `learned.md` first** (card O4a).
12. **A feature with parts that have not ended is refused, and the refusal names its parts**: a drop of a feature ends each part (`src/lem/app/tasks/drop_feature.py`), which his word to start the feature again did not ask for.
13. **A task queued after the old one waits for the new one, which takes the old one's place in its `after`** (question 12): with no change, it waits for his "start SLUG now" past a dropped task (`src/lem/model/task/behind.py`), though the work goes on; a name added beside the old one would leave the dropped name, which `read.removal_refusal` refuses to remove without his word.
14. **Lem 0.4.33 shows the breaker's question with its three answers, with no error** (card 10a; question 16): the Inbox message this release sends keeps its three choices as sent, since Plannotator holds the message and no code of 0.4.33 builds it again, and 0.4.33 reads the stored question with three options, since `Question.options` is a tuple of strings. Its board card keeps its own line, "help or drop the task" (`board/views/panel/now.py` of `v0.4.33`), and a breaker that 0.4.33 trips itself asks its own two answers: it has no `lem task again`.

## What it will not verify

- The real close of a pull request on GitHub: the contract case runs on the fake forge; the first real start again of a task with an open pull request shows it, and the landing's review reads the `gh` call.
- Retention: past `state.keep_days` the old task's decisions fold as any dropped task's do (`src/lem/store/retention/rules.py`), which the task `ended-task-goes-whole-after-keep-days` changes; criterion 6 holds at the start again.
- Criterion 9 has no test: its test is the first real start again of a task.
