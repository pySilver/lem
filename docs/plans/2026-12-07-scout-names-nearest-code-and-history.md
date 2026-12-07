# The scout names the nearest code and what was tried there

careful: yes, because the topic "A decision that is the owner's is taken without him" is in reach: task 1 lets a reference the scout found become a direction in `directions.md`, which the plan follows as his word, and a wrong sentence there would make a guess of the scout's or a pick of Lem's his direction with no yes of his.

## Acceptance criteria

Size: full, because the change is careful, and a plan never takes the fast track.

1. The scout's report names the nearest code in the repository that already does what the request asks, with its file, its symbol and why it matches, or it says in one line that it found none and where it looked.
   1. The owner asks: "the export keeps the gift notes in their order".
   2. The scout's report has the line: nearest code, `shop/invoice.py`, `copy_notes`, which keeps the notes of an invoice in their order.
   3. For a request that nothing in the repository does yet, the line says that the scout found no such code, and where it looked.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/criteria/test_texts.py` in `tests/unit/criteria/test_texts.py`
2. The scout's report names what was tried before in the files of the nearest code (or of the request, when there is no nearest code), read from git history: a revert or a removed function, with the commit and its day, or it says in one line that it found nothing.
   1. A commit of 2026-11-02 sorted the gift notes by date in `shop/invoice.py`, and a commit of 2026-11-09 reverted it.
   2. The scout's report names both commits with their days, and says that the sort was reverted.
   3. For a place with no revert and no removed function, the line says that the scout found nothing tried before.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/criteria/test_texts.py` in `tests/unit/criteria/test_texts.py`
3. When the scout finds code that already does something similar, the interview asks whether to build the change the same way, with that guess as the first answer, and says in a few words what that code does and that a yes binds the plan; when the owner says yes, `directions.md` records it and the plan follows it.
   1. The scout's report names `copy_notes` in `shop/invoice.py`.
   2. The interview asks: "Build it the way `copy_notes` in `shop/invoice.py` keeps the notes of an invoice in their order? A yes makes it a direction the plan follows.", with that guess first.
   3. The owner answers yes.
   4. `directions.md` has the line, with his yes, and the lead's plan follows it.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/criteria/test_texts.py` in `tests/unit/criteria/test_texts.py`
4. When nobody confirmed a guess (the task goes alone, or it runs on its own at night), the guess does not go into the task's directions file, and the pull request lists it as a decision Lem took, together with the existing code it rests on.
   1. The owner says "go alone" on the task.
   2. The scout's report names `copy_notes` in `shop/invoice.py`.
   3. The question "Build it the way `copy_notes` in `shop/invoice.py` keeps the notes?" takes its guess as a decision of Lem's.
   4. `directions.md` gets no line for it, and the pull request lists the decision with `copy_notes` in `shop/invoice.py` as the code it rests on.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/criteria/test_texts.py` in `tests/unit/criteria/test_texts.py`
5. The two facts come in the scout's one report: no new agent starts, and the scout's nearest code changes only the guess of a question the interview already asks, so the owner gets no new question, page or step.
   - no test: the change adds no agent and no step of the owner's; the review reads the diff for one.

## Tasks

1. **The scout reports the two facts, and the interview uses the first one** (criteria 1 to 5).
   - `skills/lem/prompts/scout.md`: its numbered "Return" list gets two items, after item 3 and before the topics, so that the topics and the questions stay last. (a) The nearest code in the repository that already does what the request asks, or the closest to it: its file, its symbol, and in a few words why it matches; or one line that the scout found no such code, with where it looked (criterion 1). (b) What was tried before in the files of that code, or in the files of item 1 when there is no nearest code: read `git log` there for a revert, a removed function or a change made and taken back, each with its commit, its day and the subject line of its message; or one line that it found nothing tried before, with what it read (criterion 2). `git log` writes nothing, so the scout stays read-only; keep "Be quick" and say that the history read stays inside it. The nearest code is a fact about the code, not a recommendation: keep the sentence "No design, no plan, no recommendation of how to build it" true, and write no project's name or path in the file (`AGENTS.md`, "The skill knows no project"): its examples stay generic.
   - `skills/lem/stages/interview.md`, step 2, beside the sentence "What it affects comes from the scout's report": one sentence that makes the nearest code of the report the guess of the question on what the change affects (one of the six things of step 2, which that sentence already feeds from the report), which says in a few words what that code does, that a yes makes it a direction the plan follows, and what was tried there before when the report names it; with no nearest code the question guesses as it does today (criteria 3 and 5). It is the guess of a question the interview asks anyway, never a question of its own. The same sentence says when: that question is asked once the report is in, last among the questions when the report is not in yet, and the interview does not close before it. This holds the question, not the owner: the criteria wait for the report already (step 4, "when the scout's report is in and not before"), so the interview's end waits for it today, and the question asked then is the same question with its guess, not a new one. Step 2's sentence for a late report (a fact that changes what he asked for, or whether it is needed) stays as it is: the nearest code needs no such fact, since its question has not closed yet.
   - `skills/lem/stages/interview.md`, step 3, the sentence "What he names in the interview ... is a direction": add that his own yes to the guess of the nearest code is a direction too, written with his yes, and that a guess nobody confirmed (a pick Lem takes in a task that goes alone or of the night) is no direction: it stays out of `directions.md`, and its decision of Lem's names the code it rests on, which the guess's own words carry (criteria 3 and 4).
   - `skills/lem/stages/interview.md`, step 1, after the times of the scout ("on 2026-11-16 a scout took 26.7 s ... 116.5 s"): say that those times are from before the scout reported the nearest code and its history, and that the time the two add is not measured (`task.md`, the ask).
   - `tests/unit/criteria/test_texts.py`: one case that reads `skills/lem/prompts/scout.md` and asserts the two new items (the nearest code with why it matches or none with where it looked; what was tried before from `git log`, with the commit, its day and its subject, or nothing), and one that reads `skills/lem/stages/interview.md` and asserts the sentence of step 2 (the guess, what the code does, a yes makes a direction) and the sentence of step 3 (a guess nobody confirmed is no direction and stays out of `directions.md`). Each fails on the base, where the sentences are missing. Write the asserted words after the text is written, from the text, and keep each assert to the words that hold the rule.
   - `tests/unit/texts/word_limits.toml`: raise the lines of the two texts to their new counts (`wc -w`) and `total` by the same sum, by decision 1. The commit's message quotes the owner's words of 2026-12-07 that decision 1 cites.
   - Run `.venv/bin/python -I -B tests --level unit tests/unit/criteria/test_texts.py tests/unit/texts`.
   - files: `skills/lem/prompts/scout.md`, `skills/lem/stages/interview.md`, `tests/unit/criteria/test_texts.py`, `tests/unit/texts/word_limits.toml`
2. **The flow page says where the first guess of a direction comes from** (no criterion: the change makes a sentence of `docs/flow.md` incomplete).
   - `docs/flow.md`, "The standard track", step 1, after "If you name a library or an approach, the plan uses it.": in ASD-STE100, one or two short sentences that say that when code in your repository already does a similar thing, the first guess of the question about what the change affects points to that code, with what was tried there before, and that your yes makes the plan use it. A guess that Lem takes for you when the task goes alone does not bind the plan in this way. Keep the page under its aim of 800 words where it is now; it is at 1,206 (`wc -w`), so add no more than these sentences.
   - Run `.venv/bin/zensical build --clean` and check that the page builds.
   - files: `docs/flow.md`

## Decisions

1. **The word limits of the two texts go up in this branch** (decision 4 of the task's record). `skills/lem/prompts/scout.md` is at 363 of 363 words and `skills/lem/stages/interview.md` at 5,592 of 5,593, with 14 words free under the total (`tests/unit/texts/test_word_counts.py` on the base). The owner's words of 2026-12-07 make the limits soft: "Fuck the limits, I don't recall I set them. Anyway those limits should be treated as soft limits, not hard. If hard is still recommended, lets put it x2 soft word limits." The task `word-limits-are-soft`, which puts that into the test, is in its build. Cutting about 80 words out of a prompt of 363 would remove rules. When that task lands first, the rebase keeps its form and these counts.
2. **The criteria take the personas' rewrites that keep each rule** (decisions 5 to 9 of the record), by the ruling "When the personas flag a criterion and give a rewrite that keeps its rule, the rewrite is taken". Left out as new rules, not rewrites: the pull request names the nearest code (teammate, criterion 1), and Lem's pick keeps away from a reverted approach (developer, criterion 4).
3. **The test is a text case.** A scout and an interview are agents' reads, and no unit runs one. `tests/unit/criteria/test_texts.py` already holds sentences of `skills/lem/stages/interview.md` that carry the owner's rulings, so the new rules get cases of the same kind.
4. **One sentence of step 3 holds the rule for a task that goes alone.** "Without him" in `skills/lem/stages/interview.md` sends each question to `lem ask put`, which takes the recommended option and logs a decision of Lem's; nothing there writes `directions.md`. The new sentence of step 3, which every path reads, says that such a pick is no direction, so "Without him" needs no line of its own.
5. **A report with no scout keeps its form.** An investigation's report and a fast-track builder's report stand in for the scout's (`skills/lem/stages/interview.md`, step 1). They carry no nearest code, and the interview then guesses as it does today, by the sentence of step 2.

## What it will not verify

- A real scout's report with the two facts, and the time they add: the next task with an interview is the real test, and the time stays not measured.
- A real interview that asks the guess of the nearest code, and a real task that goes alone and keeps that pick out of `directions.md`: the text cases hold the words the agents read.
