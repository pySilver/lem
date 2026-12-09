# A sketch before the build

careful: yes, because "A criterion's test is taken as its proof when it is not" and "A pull request says green when it should not" are in reach of task 1: a sketch with fake data in the criteria explainer, which the merge agent reads (`skills/lem/prompts/merge.md`, Read step 1), could be taken as a picture of the change, where `skills/lem/prompts/writing.md` allows only pictures of the real product; and task 2 adds a bullet to `docs/rulings/rulings.md`.

Source: the owner's answer "A rule now" in his Inbox (thread msg_01M99155W1CNQ7GP8P20VNRDEJ, 2026-12-07) to P3 of the proposals from "A field guide to Claude Fable: finding your unknowns"; the ask is in the task's `task.md`.

## Acceptance criteria

Size: full, because it changes the stage text that makes the criteria page's explainer, the evidence rule of the writing guide, the merge agent's read of pictures, the rulings list and a docs page.

1. When acceptance criteria wait for the owner's yes and their outcome is something a person sees (a page, a layout, the text a command prints), their explainer page shows a sketch of that outcome with fake data, marked as a sketch, before any builder starts.
   1. The criteria of board-task-cards wait for his yes: "the task panel shows each task of the plan as a card".
   2. Its explainer page `explainer/criteria-1.html` shows a drawing of the task panel with three made-up tasks, "Task A", "Task B" and "Task C".
   3. The drawing carries the words "Sketch, not the product".
   4. He sees it before any builder starts, and approves or writes his note.
   - no test: the rule is text of `skills/lem/stages/interview.md`, which an agent follows; a stage file has no test, and its test is a real task (AGENTS.md, "Checks").
2. When the criteria leave the layout open, the page shows two labeled sketches, and the lead builds the one that my note picks; with no pick, Lem chooses one and lists it with its reason in the pull request.
   1. The criteria of board-task-cards leave open whether the tasks show as a list or as cards.
   2. The explainer page shows "Sketch A: a list" and "Sketch B: cards", each marked as a sketch.
   3. His note "B" goes into `directions.md` as a direction, and the lead builds cards.
   - no test: the rule is text of `skills/lem/stages/interview.md`, which an agent follows; a stage file has no test.
3. Criteria whose outcome no person sees get an explainer page with no sketch. Example: the criteria of task-record-keeps-its-key change the form of a record; their explainer page has its story and its chart, and no sketch.
   - no test: the rule is text of `skills/lem/stages/interview.md`, which an agent follows; a stage file has no test.
4. A sketch is never evidence of the change: it stays in the criteria's explainer page, and no sketch is saved as a picture in `media/`, linked from a report, put on the pull request or its explainer page, or read by the merge agent as a picture of the change. The writing guide says so beside its rule that evidence is never a mock or a drawing.
   1. `explainer/criteria-1.html` of board-task-cards holds its sketch.
   2. The report links `media/task-panel-before.png` and `media/task-panel-after.png`, taken from the running board.
   3. The pull request's picture and the merge agent's review show those two, and never the sketch.
   - no test: the rule is text of `skills/lem/prompts/writing.md` and `skills/lem/prompts/merge.md`, which agents follow; a prompt file has no test.
5. The rulings list holds the owner's ruling as one bullet, in his words "A rule now", in the group "The board and the pages for him" after "Stories, flowcharts and pictures, early", with his day 2026-12-07.
   - no test: `tests/unit/guides/test_rulings.py` checks the form of every bullet and passes on the base too, so it holds the form, not this bullet.
6. The docs page on the explainer page says that the criteria's explainer page shows a sketch of an outcome a person sees, marked as a sketch, two when the layout is open, and that a sketch is no picture of the change.
   - no test: a sentence of `docs/when-lem-needs-you.md`; `.venv/bin/zensical build --clean` shows that the docs still build.

## Tasks

1. **The rule in the texts the agents follow.** Serves criteria 1 to 4. In step 6 of `skills/lem/stages/interview.md`, where the criteria's ask takes the session's explainer first (`--kind criteria`), the page of a set of criteria (the fast track's one criterion is a line, with no explainer and no sketch): when the outcome is something a person sees, the explainer page shows a sketch of it with fake data, with the words "Sketch, not the product" on it; two sketches, labeled "Sketch A" and "Sketch B", when the criteria leave the layout open, and a note that picks one is a direction as that step reads a note; no sketch when no person sees the outcome. With no pick of his, the lead's pick between the two is a decision in doubt on the ladder, logged, so the pull request lists it with its reason. A sketch of the text a command prints is a block of made-up output, not a picture; the sketch sits beside the criterion it shows and keeps the page short. A new part "A sketch" in `skills/lem/prompts/writing.md`, beside "A picture": what a sketch is, that it lives only in the criteria's explainer page, and that it is never evidence (never in `media/`, a report, the pull request or its explainer page, also when no screenshot could be taken: then the `No picture:` line stands alone); the line "Never a mock, a drawing or an edited picture" stays, and names the sketch as the one drawing allowed, and where. In `skills/lem/prompts/merge.md`, step 2 of "Read": a sketch in a criteria explainer page is what the owner saw before the build, and never a picture of the change. Files: `skills/lem/stages/interview.md`, `skills/lem/prompts/writing.md`, `skills/lem/prompts/merge.md`.
2. **The ruling and the docs.** Serves criteria 5 and 6. One bullet in `docs/rulings/rulings.md`, group "The board and the pages for him", directly after "Stories, flowcharts and pictures, early", in the form AGENTS.md gives: the rule in one plain bold sentence (a page that asks his yes to the criteria of an outcome a person sees shows a marked sketch with made-up data, and a sketch is never evidence of the change), then `His word: "A rule now".`, as the bullets with "okay" and "agree" have it, and the day (2026-12-07). One or two sentences in the section "The explainer page" of `docs/when-lem-needs-you.md`, in ASD-STE100, that say what the criteria's explainer page shows for an outcome a person sees and that a sketch is never proof that the change works: the proof is screenshots of the real product. Run `tests/unit/guides/test_rulings.py` and `.venv/bin/zensical build --clean`. Files: `docs/rulings/rulings.md`, `docs/when-lem-needs-you.md`.

## Decisions the plan takes

- **Who draws the sketch:** the session that makes the criteria's explainer page, in that same page, with the skill it already loads for it (plannotator-visual-explainer); no agent of its own. It rests on step 6 of `skills/lem/stages/interview.md` and the harness file's `ask-owner.md`, "The explainer", where the session makes the page. The ask's cost line, "one agent and its wait", is the upper bound; a second agent would add a wait to every such task.
- **Where the rule lives:** step 6 of `skills/lem/stages/interview.md`, the one place the criteria page's explainer is made. The criteria a lead wrote reach the same page through `stages/plan.md` ("put them to him here, by steps 6 and 7 of `stages/interview.md`"), so that path takes the rule with no edit. Not the harness file `ask-owner.md`: the rule names no tool.
- **The fast track's one criterion has no sketch** (talk, question 1): its ask is a line, not a page (`src/lem/model/asks/criteria_text.py`, `kind_of`: "a line for the fast track's one criterion"), a line has "no picture, no chart, no table" (`skills/lem/harness/claude-code/ask-owner.md`, "A line or a page"), and a line needs no explainer page (`src/lem/model/asks/explaining.py`, `refused`). Criterion 1 names "their explainer page", which such an ask does not have; the one criterion of a plain change states its outcome exactly in the sentence ("the button says Save, not Submit", `stages/new.md`, step 4), and a page in its place would add a touch to every small task of somebody else's ticket. Task 1's text in step 6 says that the rule is for the criteria's page, so that no agent turns a line into a page to show a sketch.
- **His early yes:** when the owner types his yes before the read is in and the read finds no doubt, step 6 of `skills/lem/stages/interview.md` freezes the criteria with no page, so no explainer and no sketch reach him. The criteria then no longer wait for his yes, which is criterion 1's condition; his early yes is his choice to see no page. The dialectic's antithesis named this path (decision 6); the plan keeps it as it is.
- **The personas' notes taken into task 1 with no change of a criterion:** the developer's "a block of made-up output, not a picture" for a command's output, and "the sketch must sit next to the criteria"; the developer's "what happens when no real screenshot can be taken", which the `No picture:` line of `skills/lem/prompts/writing.md` already answers; the teammate's worry that the sketch reaches the diff, which `.lem/.gitignore` (`state/`) already rules out. The newcomer's wish to turn the sketches off is left out: no setting is asked for, and a key of the settings is a part the rulings weigh on its own.
- **When the layout is open:** the session's judgment from the criteria and the talk, with no record and no field: a sketch is a part of a page, not a state of the task.
- **The mark:** the fixed words "Sketch, not the product", so that the owner, the merge agent and a later reader tell it from a screenshot at a glance.
- **Only the criteria's explainer page:** the interview's own page and the pull request's page get no sketch; the ask names the criteria explainer, and at the pull request the real screenshots are the evidence (decision 3 of the task).
- **The word limits:** `skills/lem/stages/interview.md` is 5,960 words against its line of 5,593 (`wc -w`, 2026-12-09), in the soft band; the edit adds a few sentences and stays under the ceiling of two times the line (`docs/rulings/rulings.md`, "Each line of `tests/unit/texts/word_limits.toml` is a soft limit"). No line goes up.

## What it will not verify

- That a session draws a good sketch: the rule is text an agent follows, and only a real task with a criteria page shows it.
- That the merge agent never reads a sketch as evidence: only a real merge review shows it.
