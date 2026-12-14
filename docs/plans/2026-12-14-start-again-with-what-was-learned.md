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
  C --> F{"Proof holds, task not ended, worktree clean?"}
  E --> F
  F -->|"no"| G["Lem refuses, and nothing changes"]
  F -->|"yes"| H["learned.md is written, a tag keeps the old tip"]
  H --> I["The old task ends dropped, its line names the new task"]
  I --> J{"Pull request open?"}
  J -->|"yes"| K["Lem closes it with a comment that names the new task"]
  J -->|"no"| L["The old worktree and branch go"]
  K --> L
  L --> M["The new task opens from the base, with learned.md and his word on record"]
  M --> N["Its interview proposes the old approved criteria"]
```

The steps run in this order, each one that writes after every refusal:

1. The refusals, with nothing written: no proof of his word (criterion 1); the task ended, with the line that names `/lem new` (criterion 2); the forge merged its pull request meanwhile (the drop's `merged_refusal` in `src/lem/app/tasks/drop.py`); a feature with parts that have not ended; a worktree with changes or untracked files, named one by one (criterion 4); a worktree in use, or registered elsewhere, with the cleanup's own lines (`Facts.held` in `src/lem/model/landing/clean.py`); a probe of the task that stands; a tag of that name at another commit.
2. The new slug, `resumes.next_slug` (`gift-note-export-2`).
3. `learned.md`, into the old task's directory, while its worktree still holds its plan (criterion 8).
4. The tag `lem/again/OLD-SLUG` on the old branch's tip (criterion 3).
5. The old task's drop under the step lock it holds, with the line `started again as NEW-SLUG` (criterion 6): its decisions and criteria are not touched.
6. The close of its open pull request, with its comment (criterion 5). The old task is `dropped` already, so the board server's `lem land merged` that sees the close finds an ended task.
7. The removal of the old worktree, then of the old branch at the tip the tag holds (criterion 3).
8. The new task (criterion 7): the `as_request` path of `src/lem/app/tasks/goes_on.py` with the branch cut from origin's base, the old notes and `learned.md` carried, and his word as the new task's first decision.

A run cut off after step 5 leaves the old task `dropped` with that line and no new task: the same command run again finishes steps 6 to 8, with the same proof, and the refusal of an ended task does not take that case.

## Tasks

1. **The ports the start again needs.** Serves criteria 3, 4 and 5. Tests after: the shape of each port decides where its contract case goes.
   - Git: a tag at a commit (refused when the name holds another commit, nothing when it holds that one), and the names of the files with changes or untracked in a worktree (`src/lem/adapters/git_cli_facts.py` keeps only a yes or no today). The branch's delete with its expected tip and the worktree's removal exist (`branch_delete`, `worktree_remove` in `src/lem/ports/git.py`).
   - Forge: the close of a pull request with a comment of text only (`comment` in `src/lem/ports/forge.py` takes a picture today), in `src/lem/adapters/forge_gh_pulls.py` or `forge_gh_comments.py`, and the fake forge of `tests/fakes/`.
   - Files: `src/lem/ports/git.py`, `src/lem/ports/forge.py`, the adapters `git_cli_*.py` and `forge_gh_*.py`, `tests/fakes/`.
2. **`learned.md` from the old task's files.** Serves criterion 8. Tests after: criterion 8 reaches no topic, so it takes no test unless the tester finds one.
   - A model function that takes the texts it finds and gives the file: what the first attempt tried (the plan's `## Tasks`, `handoff.md`'s settled part), what stopped it (each `breaker-N.md`, whatever its number, and `handoff.md`'s open and failed parts), what still holds (the approved criteria by number, the owner's decisions), and a line that names each file it looked for and did not find. It takes named parts of each file, never a whole file: the whole files go with it into the new task's directory (`carry.taken`).
   - The app part reads `talk.md`, `criteria.md`, `handoff.md`, the breakers and the decisions from the task directory, and the plan from the old worktree (`plan_of` in `src/lem/app/criteria/where.py`), and writes `learned.md` into the old task's directory.
   - Files: a new `src/lem/model/task/learned.py`, a new `src/lem/app/tasks/learned.py`, `src/lem/model/task/resume_reads.py` (`learned.md` among the notes it carries).
3. **`lem task again SLUG`, the act.** Serves criteria 1 to 7. Tests first: each refusal and each end state is written in the criteria, and a red case tells the builder what to make.
   - The command takes `--typed SENTENCE` or `--reply ID`, and `--ask`. With a breaker that waits, the act is the breaker's (`Act(kind="breaker")`, its moment the stop, its pick the Start again label; `src/lem/app/decisions/owner_word.py`). With none, `--ask` puts the start again to him through the task's asks (a line in the session while the task is in its talk, else the task's Inbox thread, as `ask-owner` places any question), with what it does to this task ("its branch goes under the tag `lem/again/SLUG`, its worktree goes, pull request 412 closes"), and only his answer after that ask proves it. A sentence he typed before the moment Lem put it to him proves nothing.
   - The steps of "How it works", in that order, under the old task's step lock (`steps.waited`, as `drop.dropped` takes it), after the old task's checks are stopped as the drop stops them.
   - The new task: same ask, `resumed_from` the old slug, `shaping`, a branch `TYPE/NEW` and a worktree cut from origin's base tip at the start again (`worktree.made` with no start), the old task's `owner_careful`, `plan_only`, `owner_review`, `order` and `after` carried, and a `Taken` decision `--by owner` with his proof: "the owner started OLD again". A part of a feature rejoins its feature (`feature.rejoined`). Each queued task whose `after` names the old task gets the new one in its `after`, under its own lock, as `feature.added` does for a part, so that the queue rule (`feature_parts.went_on`, `model/task/behind.py`) waits for the new task in the old one's place.
   - The run again that finishes a cut-off start again (step 5 done, no new task).
   - `lem task show SLUG` gives the newest state line beside the first line (`src/lem/app/tasks/listing.py`, `shown`), a key of the output and no key of the record.
   - What it prints: the new slug, the tag, the closed pull request, and its `next`, `lem session open NEW --why owner`.
   - Files: a new `src/lem/app/tasks/again.py` (and a second module when the wemake member limit needs one), `src/lem/cli/task/` (the command), `src/lem/app/tasks/goes_on.py`, `src/lem/model/task/resumes.py`, `src/lem/app/tasks/listing.py`.
4. **His word only, and the breaker's three answers.** Serves criteria 1 and 10. Tests after: the guard's patterns and the record's form decide the cases.
   - `lem task again` is a command in the owner's name in any form: `ANY_FORM` in `src/lem/hooks/reach_owner.py` and its text match, and the same pattern in `hooks/run`, so that no agent the session starts runs it.
   - The breaker's question: `OPTIONS` of `src/lem/model/task/breaker_question.py` gets `again` between `help` and `drop`, and its text "help, start again or drop the task?"; `body.CHOICES["breaker"]` and `body.BREAKER` in `src/lem/addons/inbox/body.py` ("Help, Start again or Drop?", with the choice "Start again — the task starts over from the base, with what it learned"); a breaker with options asks "A, B, Start again or Drop?" (`src/lem/addons/inbox/breaker_ask.py`); the board's breaker card names the third way (`src/lem/board/views/panel/breaker_ways.py`). His reply that picks Start again proves `lem task again SLUG --reply ID` and no `lem decisions log`.
   - Criterion 10: the records of `tests/unit/store/records/` and `before.py` show that 0.4.33 reads the stored question with three options, the dropped task's record and the new task's.
   - The guard tests that pin "help or drop" (`tests/unit/task/test_parked_record.py`, `test_criterion_8_*`) change with the rule: when `docs/rulings/history.md` names one, its line names the replacement.
   - Files: the files named above, `tests/unit/owner/word_world.py`, `tests/unit/addons/outside/breaker-20.md` where a case reads the prompt.
5. **The stages.** Serves criteria 2 and 9. Tests after: a stage file has no test; its test is a real task.
   - A new `skills/lem/stages/again.md`: his word ("start it again", "start over", his pick of Start again in the Inbox), the ask first when no breaker waits, the command with his proof, the session that opens the new task's session with the `next` it printed and closes itself (`--why owner --when-unselected`), and his line: where the work goes on, the tag, the closed pull request. A refusal for uncommitted files is said with its list, and he says it again after he commits or removes them.
   - `skills/lem/commands.md`: the row and his plain words that reach `again.md`; `skills/lem/stages/breaker.md`, "After it": three answers; `skills/lem/stages/correct.md`, the drop as one of his three answers to a breaker; `skills/lem/SKILL.md`, the hold `breaker` "waits for his help, his start again or his drop"; `skills/lem/stages/park.md`, the line "a breaker that comes back offers his help and drop only".
   - `skills/lem/stages/new.md`, "A request a resume made": a task with `learned.md` reads it before the first question, shows him two or three of its lines, puts the old task's approved criteria (`lem criteria approved OLD`) to him as the proposal in place of the old `criteria.md`, and asks only what `learned.md` leaves open; with no approved criteria, the interview runs as for a new request, `learned.md` first; its branch is the new one from the base.
   - Files: the stage files named.
6. **The documents.** Serves no criterion. The writer takes it.
   - `docs/when-lem-needs-you.md`, "The circuit breaker": it names Help and Drop only; Start again goes beside them, with what stays (the tag) and what goes (the worktree, the branch, the open pull request). `docs/index.md`, the commands table, when it lists the answers.
   - `docs/rulings/rulings.md`: his ruling of 2026-12-14 as one bullet under "A decision without him: the ladder, the experts and the breaker": a breaker asks help, start again or drop, and his start again ends the task and opens it anew from the base with what it learned.

## The decisions of the plan

Each is logged with `--by lead`; the plan talk reads them as claims.

1. **His word is kept on the new task.** Criterion 1 keeps his answer on record and criterion 6 keeps the old task's decisions "as before": a decision on the old task would add a line there (`src/lem/model/decisions/log.py`), and a new kind of journal entry does not read in 0.4.33 (`src/lem/records/journal/entry.py`). So his proof is the new task's first decision, `Taken` by owner, which its pull request lists.
2. **With no breaker, Lem puts the start again to him first** (card 2b). The rule "his word from before does not count" (`SKILL.md`, "His word carries its proof") and the grilling's case: a "start it again" refused for `notes.txt` would else still prove a later start again he did not repeat. The cost is one answer, the one that also proves.
3. **The tag is `lem/again/OLD-SLUG`, and the copy of the branch on GitHub stays** (card 3a): Lem pushes nothing and deletes nothing on GitHub, and the name is no `vX.Y.Z`, which `scripts/release.py` reads.
4. **The refusal names the files for changes and untracked files; the other states of a worktree in use refuse with the cleanup's own lines** (card 4a).
5. **The closing comment says why and names the new task, its branch and the tag** (card 5a). The new pull request does not link back: its record names the old task.
6. **The new branch is cut from origin's base tip at the start again** (card 7a).
7. **`learned.md` is written in the old task's directory first, then carried into the new one; it reads each breaker document** (card 8a): the plan is in the old worktree, which step 7 removes.
8. **The new interview shows two or three lines of `learned.md`, proposes the old approved criteria and asks only what it leaves open; his careful word, his stop after the plan, his "I review this one" and his order carry to the new task** (card 9a): each is his word on the same ask.
9. **A breaker with options asks "A, B, Start again or Drop?"** (card O1a).
10. **A task with no branch yet (in its shape) gets no tag and no removal, and the line says so** (card O2a): criterion 3 has no tip to keep there.
11. **With no approved criteria, the new interview runs as for a new request, `learned.md` first** (card O4a).
12. **A feature with parts that have not ended is refused, and the refusal names its parts**: a drop of a feature ends each part (`src/lem/app/tasks/drop_feature.py`), which his word to start the feature again did not ask for.
13. **A task queued after the old one waits for the new one**: with no change, it waits for his "start SLUG now" past a dropped task (`src/lem/model/task/behind.py`), though the work goes on.
14. **Lem 0.4.33 shows the breaker's question with its three answers, with no error** (card 10a): `Question.options` is a tuple of strings.

## What it will not verify

- The real close of a pull request on GitHub: the contract case runs on the fake forge; the first real start again of a task with an open pull request shows it, and the landing's review reads the `gh` call.
- Retention: past `state.keep_days` the old task's decisions fold as any dropped task's do (`src/lem/store/retention/rules.py`), which the task `ended-task-goes-whole-after-keep-days` changes; criterion 6 holds at the start again.
- Criterion 9 has no test: its test is the first real start again of a task.
