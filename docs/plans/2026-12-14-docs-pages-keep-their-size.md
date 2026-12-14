# The guide pages of `docs/` keep their size

careful: yes. The check turns the owner's ruling "A guide of `docs/` aims at under 800 words ... The
800 is no hard rule" into a ceiling at two times each page's line, and the change records a new
ruling beside it: his topic "A change bends a ruling of the owner". He agreed to the three layers
on 2026-12-14 ("I agree", `talk.md` of the task), and the review reads the change against that word.

## Acceptance criteria

Size: full, because the change adds a check that fails a landing, a note on the landing's last line, a rule for the writer, a rule of the project and a ruling.

1. Each guide page in the site's nav gets a word limit of 800, or its word count on today's base if
   that is higher, and fails only past twice that limit; the guides together get a limit equal to
   today's total and fail only past twice it (codex.md: limit 800, fails past 1,600; settings.md:
   limit 1,931, fails past 3,862; all 15 pages: limit 13,432, fails past 26,864); plans, backlog,
   rulings and free-hour get no limit.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/texts/test_word_counts.py` in `tests/unit/texts/test_word_counts.py`
2. The unit level fails a guide page only past two times its line, and the guides together only
   past two times their total, and the failure says what to do.
   1. A task takes `docs/codex.md` to 1,601 words.
   2. `.venv/bin/python -I -B tests --level unit tests/unit/texts` fails, and names
      `docs/codex.md`, its 1,601 words, its ceiling of 1,600, and that words come out of the page
      because only the owner raises a line.
   3. With the page at 1,600 words, the same run passes.
   4. A new page in the nav with no line fails the same run, which names the page and the line
      to add.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/texts/test_word_counts.py` in `tests/unit/texts/test_word_counts.py`
3. A landing whose diff makes a guide page longer than its line names that page on the last line
   of its landing level, and the note fails nothing.
   1. A task takes `docs/merge.md` from 1,082 to 1,150 words, and the guides to 13,500.
   2. The landing's last line ends with
      `over the soft word limit: docs/merge.md 1,150 of 1,082, ceiling 2,164; all guides 13,500 of 13,432, ceiling 26,864`.
   3. A guide page over its line that the diff does not change is not named, and the guides'
      sum is named only when the diff changes a guide page.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/texts/test_word_counts.py` in `tests/unit/texts/test_word_counts.py`
4. "The rules of a document" in `agents/lem-writer.md`, which the fast track's builder reads too,
   tells the writer to change a sentence before it adds one, to cut a page past the word limit
   that the project's docs rules give it back to that limit or say why in its report, and to give
   in its report the words of each page it changed, before and after, in words that hold for any
   project: a writer that takes `docs/flow.md` from 958 to 990 words reports
   `docs/flow.md: 958 -> 990 words`.
   - no test: a rule in a text for agents (`agents/lem-writer.md`), whose test is a real task, as `AGENTS.md` says for the texts for agents; it reaches no topic of `flow.topics` and no compatibility rule, and the size of a page it tells the writer to keep is held by criterion 2's case
5. The docs bullet of `AGENTS.md` says that a guide page holds what a developer does, sees or
   types, and the fix when a step stops, and that internals (state files, locks, timers, retries,
   record fields) go to the stage files and the docstrings.
   - no test: a sentence of the project's rules in `AGENTS.md`, a text for agents; it reaches no topic and no compatibility rule, and no test holds a sentence's wording
6. `docs/rulings/rulings.md` holds the owner's ruling of 2026-12-14 as one bullet under "The
   README, the guides and the logo": each guide page has a soft word line, the check fails a page
   only past two times its line and the guides only past two times their total, and a line goes
   up only on his word.
   - no test: a bullet of `docs/rulings/rulings.md` that records the owner's ruling of 2026-12-14; it reaches the topic "A change bends a ruling of the owner", and whether its words say what he agreed to in the task's `talk.md` is the review's read, since no test holds a sentence's wording

## How it works

Criteria 2 and 3 together give each guide page one of three results, by its count of words, and
give the sum of the guides the same three results against their total. The two checks are apart:
a page within its line can still take the sum over the total, and the sum can fail while each page
is within its ceiling. This is the chart of the approved criteria with the guides' sum drawn in
beside the page; no criterion changes.

```mermaid
flowchart TD
  A["A task changes a guide page"] --> P{"The page's words over its line?"}
  A --> S{"All guides' words over their total?"}
  P -->|"no"| C["Nothing is said of the page"]
  P -->|"yes"| PD{"Over two times the line?"}
  PD -->|"no"| PE["The landing's last line names the page, and the landing goes on"]
  PD -->|"yes"| F["The unit level fails, and the writer cuts the page or the owner raises the line"]
  S -->|"no"| SC["Nothing is said of the sum"]
  S -->|"yes"| SD{"Over two times the total?"}
  SD -->|"no"| SE["The landing's last line names all guides, and the landing goes on"]
  SD -->|"yes"| SF["The unit level fails, and the writer cuts words or the owner raises the total"]
```

## Tasks

1. **The guides join the soft word limits, and the landing names a changed page past its line**
   (criteria 1, 2 and 3). Tests after: the shape of the counts and of the band, which the builder
   picks, decides where the cases go. The builder edits no test (rule 3 of
   `agents/lem-builder.md`); the tester's run 2 takes the test and its proof (the last bullet).
   - `tests/words.py` counts the guide pages too: the pages of the nav of `zensical.toml`, read
     in one place for both this file and `tests/sentences.py` (`sentences.guides`, without
     `README.md`), never a second reader of the nav. A word is a whitespace split, as for the
     texts for agents. `findings` gives a page past two times its line, a nav page with no line,
     a line with no page and the guides' sum past two times their total, each with the act it
     asks for, as the messages of the texts for agents do. The message of a page with no line
     says to add its line at 800, or at its count when that is higher, and nothing more: no other
     page's line changes, since criterion 1 keeps each line at 800 or the page's count on the
     base, and the guides' total, which does not go up (decision 4), holds the words that moved.
     The agent texts' message, which lowers the lines a new text's words came from, stays theirs.
     `soft` gives the guides' soft band beside the agent texts' band.
   - `tests/unit/texts/word_limits.toml` holds the guides in a table of their own, `[guides]`,
     with its own `total`, after the agent texts' lines; the header comment says which texts
     each part counts and the rule of a line. The agent texts' lines and `total` do not change.
   - `tests/levels.py` and `tests/__main__.py`: the landing's note names each guide page of the
     band that the diff changes, then the guides' sum as `all guides W of T, ceiling C` when it
     is over the total and the diff changes a guide page; with a diff it cannot read, every page
     of the band and the sum, as for the texts for agents. The module docstrings say so.
   - The order of the last line: the note of the soft word limit comes last, after the note of
     the 25-word rule, and in it the guide pages and `all guides` come after the texts for agents
     and their sum. Criterion 3 says the line "ends with" the guides' part, and `docs/merge.md`
     has a sentence of 37 words today (`sentences.long_of`), so a task that changes that page
     names it in the 25-word note too: with the order of today, `landing_line` puts that note
     last. The docstrings of `landing_line`, `levels` and `tests/__main__.py` say the new order.
   - Files: `tests/words.py`, `tests/sentences.py`, `tests/unit/texts/word_limits.toml`,
     `tests/levels.py`, `tests/__main__.py`.
   - The test, the tester's in run 2: `tests/unit/texts/test_word_counts.py` checks the guides on
     the real tree, and its docstring says so. The tester takes its own break of rule 2 of "The
     rules of a test" as written: it deletes the guide-counting lines in its break copy, finds no
     base test that catches that, and writes the test. The run of the "done when" of `task.md`
     (a guide page past two times its line, and
     `.venv/bin/python -I -B tests --level unit tests/unit/texts` failing) is the review's check of
     the pull request, not the tester's.
2. **The writer's rule** (criterion 4). No mark: a text for agents, whose test is a real task.
   - In "The rules of a document" of `agents/lem-writer.md`, a rule that a writer changes a
     sentence before it adds one; that a page past the word limit the project's docs rules give it
     (rule 3 names where they are) is cut back to it, or the report says why; and that the report
     gives each changed page's words before and after (`wc -w`). The skill knows no project: no
     path of Lem's own and no 800 in the rule. Add the before-and-after field to "Your report" too.
   - The file has 846 words against a line of 746 in the table; the line does not go up. Take
     words out of the same file where a sentence says again what another says, and give its count
     before and after in the report.
   - Files: `agents/lem-writer.md`.
3. **The documentation task** (criteria 5 and 6), the writer's.
   - `AGENTS.md`, the bullet "Documentation describes the current state": a guide page holds what
     a developer does, sees or types, and the fix when a step stops; state files, locks, timers,
     retries and record fields go to the stage files and the docstrings. Say there too that each
     page has a soft line in `tests/unit/texts/word_limits.toml`, where the aim of 800 words now
     stands. The "Checks" part names no word-count test, and it gets no new sentence.
   - `docs/rulings/rulings.md`: one bullet under "The README, the guides and the logo", in the
     form of "Rules for a change here" of `AGENTS.md`, with his day 2026-12-14 and his words "I
     agree" only where they are the rule's limit. The bullet of 2026-11-22 on the 800-word aim
     stays as it is.
   - Search the other documents for a sentence the change makes false: the word-limit table's
     description in any guide or rule file.

## Plan talk

Who argued the plan:

- Reviewer: Codex, GPT 6.3 Astra, effort high, as its pane's status line showed them (seat
  `codex/gpt-6.3-astra:high`, from `.lem/settings.toml`). Another family than the defender.
- Defender: Claude Code, Opus 5.5, effort high, as its pane's status line showed them.

The reviewer's say-back agreed with the criteria and with the code, so there was no question 1.
The talk had six turns, in `talk-turns.md` of the task directory.

The list, as the reviewer gave it:

2. **The chart judged a page alone.** "How it works" said "Nothing is said" of a page within its
   line, while criterion 3 names the guides' sum over their total. Settled: the chart draws the
   guides' sum beside the page (70abd39e7). The reviewer held that each branch's "the landing goes
   on" conflicts with a fail of the other branch; refuted with criterion 3 ("the note fails
   nothing") and `run_landing` of `tests/__main__.py`, which prints the notes after a failed level
   and returns 1, so both results hold at once. Settled by the two, not checked by the review.
3. **The guides' no-line message lowered other pages' lines below 800**, as the agent texts'
   message does, against criterion 1. Settled: a new guide page takes its line at 800 or its
   count, and no other line changes; the guides' total holds the moved words (70abd39e7). Settled
   by the two, not checked by the review.
4. **The 25-word note came last on the landing's line**, so criterion 3's "ends with" failed on a
   change of `docs/merge.md`, which has a sentence of 37 words. Settled: the soft word note comes
   last, the guides after the texts for agents in it (70abd39e7). Settled by the two, not checked
   by the review.
5. **Who proves the check's failure.** Task 1 gave the test and its break to the builder, whom
   rule 3 of `agents/lem-builder.md` keeps from tests. Repaired (70abd39e7): the tester's run 2
   takes the test, and proves the "done when" of `task.md` with a guide page past two times its
   line in its break copy. The reviewer held: the break of rule 2 of "The rules of a test" in
   `agents/lem-tester.md` deletes the change's lines in a clone of the committed tip, an oversized
   page is no such break, and rule 4 forbids the folder run `task.md` names. No refutation: a
   design choice, between the repaired text (the tester proves the "done when" with an oversized
   page) and the tester's own rule 2 break with the "done when" left to the review. `stages/plan.md`,
   step 5, took it: the question gate judged it checkable, by rules 2 and 4 of "The rules of a
   test" in `agents/lem-tester.md` and the ruling "A test only for a break worth catching" ("The
   review proves that criterion"), so task 1 now gives the tester its own break and the review
   the "done when" run (decision logged by the gate).
6. **The "Checks" part of `AGENTS.md` names no word-count test.** Repaired (70abd39e7): "Checks"
   gets no new sentence. The reviewer held: the new clause "names no test by its file" is false,
   since `AGENTS.md` names `tests/unit/guides/test_rulings.py` there. No refutation: a design
   choice, between the clause as written and a sentence that says only that "Checks" gets no new
   sentence. `stages/plan.md`, step 5, took it: the question gate judged it checkable, the text
   of `AGENTS.md` names test files in "Checks" (`tests/gates.py`, `tests/unit/guides/test_rulings.py`),
   so task 3 now says that "Checks" names no word-count test (decision logged by the gate).

No repair added a mechanism: the repair of 3 removed one (the lowered lines). No question was
raised after the first turn, and no addition was refused.

What changed in the plan, by task:

- "How it works": the chart has the guides' sum beside the page (question 2).
- Task 1: the guides' no-line message (question 3); the order of the landing's last line
  (question 4); the builder edits no test, the tester's run 2 takes the test with its own break,
  and the review takes the "done when" run (question 5 and the gate's pick).
- Task 3: the "Checks" part of `AGENTS.md`, which names no word-count test, gets no new sentence
  (question 6 and the gate's pick).

## Decisions

1. **The guides' total is the sum of their counts on the base (13,432), not the sum of their lines
   (14,951).** It rests on the owner's goal in the talk: "Then the guides cannot double again
   without your word". A total of 14,951 has a ceiling of 29,902, more than two times the guides
   of today.
2. **The guides are the pages of the site's nav in `zensical.toml`**, the list that
   `tests/sentences.py` already reads for the 25-word note. The nav names exactly the pages the
   ask names (`docs/` without `plans/`, `backlog/`, `rulings/` and `free-hour.md`), and a page
   added to the site is added there.
3. **The guides' lines sit in `word_limits.toml`, in a table of their own with a total of their
   own.** One file holds every soft limit, as the ask says ("join the soft word limits"), and the
   texts for agents keep their total, which counts only them.
4. **A new guide page takes its line at 800, or its count when higher, with no word of the
   owner's,** as a new text for agents does; the guides' total does not go up without his word,
   so a new page that adds words shows in the sum.
5. **The ruling of 2026-11-22 stays, and the new ruling sits beside it**, as the shape settled:
   the aim of 800 words still holds, and the new bullet says the line and the ceiling.

## What it does not verify

- No guide page of `docs/` changes, so no page is looked at on the built site.
- The writer's rule is a text for agents: its test is the next task whose writer changes a page.
