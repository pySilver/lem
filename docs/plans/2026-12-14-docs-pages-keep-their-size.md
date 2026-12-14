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
2. The unit level fails a guide page only past two times its line, and the guides together only
   past two times their total, and the failure says what to do.
   1. A task takes `docs/codex.md` to 1,601 words.
   2. `.venv/bin/python -I -B tests --level unit tests/unit/texts` fails, and names
      `docs/codex.md`, its 1,601 words, its ceiling of 1,600, and that words come out of the page
      because only the owner raises a line.
   3. With the page at 1,600 words, the same run passes.
   4. A new page in the nav with no line fails the same run, which names the page and the line
      to add.
3. A landing whose diff makes a guide page longer than its line names that page on the last line
   of its landing level, and the note fails nothing.
   1. A task takes `docs/merge.md` from 1,082 to 1,150 words, and the guides to 13,500.
   2. The landing's last line ends with
      `over the soft word limit: docs/merge.md 1,150 of 1,082, ceiling 2,164; all guides 13,500 of 13,432, ceiling 26,864`.
   3. A guide page over its line that the diff does not change is not named, and the guides'
      sum is named only when the diff changes a guide page.
4. "The rules of a document" in `agents/lem-writer.md`, which the fast track's builder reads too,
   tells the writer to change a sentence before it adds one, to cut a page past the word limit
   that the project's docs rules give it back to that limit or say why in its report, and to give
   in its report the words of each page it changed, before and after, in words that hold for any
   project: a writer that takes `docs/flow.md` from 958 to 990 words reports
   `docs/flow.md: 958 -> 990 words`.
5. The docs bullet of `AGENTS.md` says that a guide page holds what a developer does, sees or
   types, and the fix when a step stops, and that internals (state files, locks, timers, retries,
   record fields) go to the stage files and the docstrings.
6. `docs/rulings/rulings.md` holds the owner's ruling of 2026-12-14 as one bullet under "The
   README, the guides and the logo": each guide page has a soft word line, the check fails a page
   only past two times its line and the guides only past two times their total, and a line goes
   up only on his word.

## How it works

Criteria 2 and 3 together give each guide page one of three results, by its count of words.

```mermaid
flowchart TD
  A["A task changes a guide page"] --> B{"Words over the page's line?"}
  B -->|"no"| C["Nothing is said"]
  B -->|"yes"| D{"Words over two times the line?"}
  D -->|"no"| E["The landing's last line names the page, and the landing goes on"]
  D -->|"yes"| F["The unit level fails, and the writer cuts the page or the owner raises the line"]
```

## Tasks

1. **The guides join the soft word limits, and the landing names a changed page past its line**
   (criteria 1, 2 and 3). Tests after: the shape of the counts and of the band, which the builder
   picks, decides where the cases go.
   - `tests/words.py` counts the guide pages too: the pages of the nav of `zensical.toml`, read
     in one place for both this file and `tests/sentences.py` (`sentences.guides`, without
     `README.md`), never a second reader of the nav. A word is a whitespace split, as for the
     texts for agents. `findings` gives a page past two times its line, a nav page with no line,
     a line with no page and the guides' sum past two times their total, each with the act it
     asks for, as the messages of the texts for agents do. The message of a page with no line
     says to add its line at 800, or at its count when that is higher, and to lower the line of
     each page its words came from, as the agent texts' message says. `soft` gives the guides'
     soft band beside the agent texts' band.
   - `tests/unit/texts/word_limits.toml` holds the guides in a table of their own, `[guides]`,
     with its own `total`, after the agent texts' lines; the header comment says which texts
     each part counts and the rule of a line. The agent texts' lines and `total` do not change.
   - `tests/levels.py` and `tests/__main__.py`: the landing's note names each guide page of the
     band that the diff changes, then the guides' sum as `all guides W of T, ceiling C` when it
     is over the total and the diff changes a guide page; with a diff it cannot read, every page
     of the band and the sum, as for the texts for agents. The module docstrings say so.
   - `tests/unit/texts/test_word_counts.py` checks the guides on the real tree; its docstring says
     so. Before the commit, break it in a throwaway copy (a guide page past two times its line)
     and give the failing line in the report (the "done when" of `task.md`).
   - Files: `tests/words.py`, `tests/sentences.py`, `tests/unit/texts/word_limits.toml`,
     `tests/unit/texts/test_word_counts.py`, `tests/levels.py`, `tests/__main__.py`.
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
     stands. The "Checks" part, where it names the word-count test, says that it counts the guides
     too.
   - `docs/rulings/rulings.md`: one bullet under "The README, the guides and the logo", in the
     form of "Rules for a change here" of `AGENTS.md`, with his day 2026-12-14 and his words "I
     agree" only where they are the rule's limit. The bullet of 2026-11-22 on the 800-word aim
     stays as it is.
   - Search the other documents for a sentence the change makes false: the word-limit table's
     description in any guide or rule file.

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
