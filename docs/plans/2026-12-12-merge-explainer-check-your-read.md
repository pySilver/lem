# Check your read: three questions at the end of the owner's merge page

careful: no, because the fold blocks no merge, records nothing and changes no verdict: Lem takes
the questions out of the merge agent's reply only after it has decided the read, and the topics on
the landing, the record and the pull request's words read nothing of the fold.

## Acceptance criteria

Size: full, because the merge agent's prompt, the record of its read and the page of the merge all change, and the docs and the rulings follow.

1. When Lem asks you to merge a change yourself, the summary page it shows you ends with a closed, optional section called "Check your read", with one to three questions about the change, and you see each answer only when you open that question.
   1. The merge agent reads task criterion-case-number-once and calls the owner.
   2. He opens the explainer page: its last part is the fold "Check your read", closed.
   3. He opens it and sees three questions, the first "A line of a case reads '2. The owner sees:'. Does the tab show it as a label or as a step?".
   4. He sees the answer to the first question only when he opens that question's own fold: "A step, with the number '2.'".
   - no test: no criterion of this task reaches a topic of `flow.topics` or the two-release rule (the rule of 2026-12-11); the review reads the page's change
2. The questions and answers show only on the explainer page; the review text that my Inbox merge question attaches and the board shows leaves them out, so the review of criterion-case-number-once still ends with its "Try it: ..." line and holds none of the three questions.
   - no test: no topic and no compatibility rule is in reach; a review file with or without the questions merges the same
3. The quiz shows only on a page that asks me to merge, and only when there are questions to show; if a later fix lets Lem merge on its own, I'm not asked and see no quiz.
   1. The merge agent's first read of a task calls the owner, and the page of that commit gets the fold.
   2. A repair makes a new commit, and the merge agent's read of it says merge: the page of the new commit has no fold, and the agent merges.
   3. In another task the merge agent calls the owner and writes no questions: the page has no fold.
   - no test: no topic and no compatibility rule is in reach; a fold on the wrong page stops nothing
4. The quiz never holds me up: I can merge without opening it, Lem keeps none of my answers, and a question that came out broken is left off the page while the merge goes ahead as usual.
   - no test: no topic and no compatibility rule is in reach: the merge read is decided before Lem reads the questions
5. The agent that reviews the merge writes the questions and answers as part of its review, with no extra agent; each question asks about something the pull request's title doesn't say (another place the change reaches, a case it leaves out, or an unusual input), and each answer says in plain words, with no file or code names, what the change does for a person.
   - no test: a change of the merge agent's prompt has no test; its test is a real task
6. `docs/rulings/rulings.md` holds, as one bullet under "The review, the pull request and the merge", the rule that a merge page that asks me to merge ends with an optional, collapsed quiz of one to three questions that Lem never records and never waits on.
   - no test: a document
7. The docs page that explains your merge page says that it ends with an optional "Check your read" section, that each answer opens on its own, that Lem records nothing of it, and that merging does not wait for it.
   - no test: a document

## How it works

Lem puts the fold on the page after the merge agent's read, since the page is made before that read
(`skills/lem/stages/land.md`, step 6, then step 7).

```mermaid
flowchart TD
    A["The merge agent replies with its review"] --> B["Lem decides the read from the whole reply"]
    B --> C{"Does the read call the owner?"}
    C -- "no: the agent merges, or another round" --> D["The page of the commit has no fold"]
    C -- "yes" --> E{"Does the review end with Check your read?"}
    E -- "no" --> D
    E -- "yes" --> F["The page gets the fold, one to three questions"]
    B --> G["merge-review.md is the review without its questions"]
```

## Tasks

1. **The merge agent's questions reach the owner's page, and only the page** (criteria 1 to 5;
   tests after: no criterion takes a test by the rule of 2026-12-11, so the tester does not start).
   Start from the candidate commit `89cb57b95` (local tag `archive/portable-lem`): take its new
   files with `git checkout 89cb57b95 -- PATH` and its edits by hand, since its base is another
   branch. Files: `src/lem/model/landing/read_questions.py` and
   `src/lem/app/landing/merge_questions.py` (new), `src/lem/app/landing/mergeread.py`,
   `src/lem/app/landing/explainer_page.py`, `skills/lem/prompts/merge.md`. Leave out the
   candidate's test file and its edits of `docs/` and the rulings. What the candidate leaves to fix:
   - The questions and answers stay out of `merge-review.md`: `mergeread.act` decides the read on
     the whole reply as today, then writes the review without the `## Check your read` section,
     in both of its writes, and puts the section on the page alone.
   - The fold goes only on the page of a read that calls the owner. Take the test Lem already uses
     to send his merge question, and not the candidate's `not read.gap`: in a change that is not
     careful, a gap is a call to the owner (`skills/lem/SKILL.md`, "One merge"); in a careful one
     a builder closes it first. A read with `base_call` "another round" calls nobody.
   - The page of the tip is edited before the record write that lets the board's server send his
     merge question, and a later read of the same tip that does not call him removes the fold.
     A tip with no page (a page given up with `--missing`) gets nothing, and nothing fails.
   - The reader takes a pair with a blank line between `Q:` and `A:`, and an answer of more than
     one line; a pair it cannot read is left out, and it never refuses.
   - The fold is the last part the owner sees: after the closed fold of files, before the fold
     "Markdown for agents", whose text gets the same questions and answers.
   - `skills/lem/prompts/merge.md`: one rule for the section, after the `Try it:` line of a review
     whose verdict is call, never on a merge; one to three pairs in the form `Q:`/`A:`; what a
     question asks and what an answer says as criterion 5 gives it; and that Lem takes the section
     out of the review and shows it on the page alone. Fold the candidate's text into the
     "Try it" paragraph so that the prompt keeps one rule for the review's end.
   - The gates (ruff format, pyrefly, wemake, import-linter) pass on the files changed.
2. **The docs and the ruling** (criteria 6 and 7; the writer). `docs/when-lem-needs-you.md`,
   "A merge that is yours": its paragraph on the explainer page of a merge says nothing of the fold;
   add that the page ends with "Check your read", one to three questions, each answer in a fold of
   its own, and that Lem records nothing and nothing waits for it. `docs/merge.md`, line 68, names
   the page: change it only when it is false now. `docs/rulings/rulings.md`: one bullet after "A
   page with no code", in the form `AGENTS.md` gives: the explainer of a merge that is his ends
   with "Check your read", at most three questions in a closed fold, each answer in its own fold,
   about what the change does for a person; no gate and no record; a merge the merge agent makes
   and a change with nothing to ask get none. His approval of 2026-12-07 was of the page's decision
   line, with no words of his own, so the bullet quotes nothing of his. Days: 2026-12-07,
   2026-12-08. Look at the changed docs page on the built site at the widths `AGENTS.md` names.
   `skills/lem/stages/land.md`, step 7 (line 406), says `lem land merge-review` writes the reply
   down as `merge-review.md` "word for word": add that the section `## Check your read` goes to
   the page alone (task 1's report).

## Decisions of the plan

- Lem, not the page's builder, puts the fold on the page: the page is made at step 6 of the
  landing, before the merge agent reads at step 7, so the builder cannot know the questions or
  whether the read calls the owner.
- The questions leave `merge-review.md`: his Inbox merge question attaches that file
  (`src/lem/addons/inbox/merges.py`), so an answer left in it is read before its fold opens. This
  is the flaw the read of the candidate named (`handoff.md`, 2026-12-10).
- The read is decided on the whole reply, before the cut, so the section cannot change a verdict.
- The answers say what a person meets, with no path or symbol, by his later ruling on the page with
  no code (`task.md`, "His later ruling"); the page's example from the approved page loses its
  "Place:" lines for that reason.

## What it will not verify

- How often the owner opens the fold: the ask says it is not measured, and the fold goes when he
  does not use it.
- That the merge agent writes good questions: the prompt asks for them; a real task shows it.
