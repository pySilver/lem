# After a conflict's repair, the page keeps what the repair did not touch

careful: yes, because a part kept from the page before the repair could still claim a check or a criterion's proof that the repaired change no longer bears out ("A pull request says green when it should not"), or leave out a decision of the repair round ("A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads"), and the page is what the owner reads before he merges.

## Acceptance criteria

Size: full, because the rule touches the landing's explainer step, the brief of the page's builder, the record of a page and the pull request's text.

1. After a builder repairs a conflict of a proposed task, the builder of the new page starts from the old page: Lem names the old page and the parts to make again, the builder makes those parts and a new picture for the new commit, copies each other part of the old page word for word, and adds a part on the repair.
   1. Pull request 412 is open at commit `aaa111`, with its page: the verdict, the checks line, five criteria with their proofs, the decisions, Today and After, what is still open, and the files.
   2. Another task lands and changes `src/shop/export.py` and `tests/unit/test_export.py`, files of 412's change.
   3. The rebase of 412 meets a conflict in those two files; a builder repairs it, and the newest commit is `bbb222`.
   4. The checks pass on `bbb222`, and Lem's review of the repair finds nothing.
   5. Lem gives the page's builder the page of `aaa111` and names the parts to make again: the proof of criterion 3, whose test file the repair changed, what is still open, since a review of the repair came after the old page, Today and After, the files, and the part on the repair.
   6. The page of `bbb222` holds the verdict, the checks line, the other four criteria and the decisions as the page of `aaa111` had them, word for word, with a new picture.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_page_kept_step.py` in `tests/unit/landing/test_page_kept_step.py`, `tests/unit/landing/kept_facts.py`, `tests/unit/landing/test_page_stands.py`, `tests/unit/landing/test_page_stands_fresh.py`
2. A part of the page is made again when what Lem gives for it differs from what the old page was made from (the verdict, the checks line, a criterion or its proof, a decision Lem or the owner took, a reason it is not green, the pull request's notes, or a review that came after the old page); a criterion's proof is made again also when the repair changed a file of its test; Today and After and the files are always made again; and when the owner looked at an earlier page, the part of what changed since his last look is made again and comes first; so no part the new page keeps tells a check, a proof, a decision or a behavior that the new commit does not bear out.
   1. The page of `aaa111` says criterion 3: "`pytest tests/unit/test_export.py`: passed".
   2. The repair of the conflict changes `tests/unit/test_export.py`.
   3. The proof line of `bbb222` reads word for word the same, since the command and its outcome are the same.
   4. Lem still names the proof of criterion 3 among the parts to make again, because the repair changed a file of its test.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_page_kept.py tests/unit/landing/test_page_kept_step.py` in `tests/unit/landing/test_page_kept.py`, `tests/unit/landing/kept_facts.py`, `tests/unit/landing/test_page_kept_step.py`, `tests/unit/landing/test_page_stands.py`, `tests/unit/landing/test_page_stands_fresh.py`
3. The new page has a part on the repair: each file the builder's resolution changed, the commits of the base that touched that file since the commit proposed before (by their subjects), and in one or two lines what the resolution kept of the task's change and of the base.
   1. The resolution of the conflict of 412 changed `src/shop/export.py` and `tests/unit/test_export.py`.
   2. The base's commit "feat(export): a date column" touched both since `aaa111` was proposed.
   3. The page of `bbb222` has the part "The repair": each of the two files, that commit, and for `src/shop/export.py` "keeps the task's gift-note column and the base's new date column, in the base's order".
   - no test: "The repair" is an account of the repair for the owner, which the page's builder writes from its prompt and the brief's two git commands; it tells no check, proof or decision, so it reaches no topic and no compatibility rule. No picture: the part is written by the page's builder only in a landing whose rebase met a conflict that a builder repaired, and no such landing ran in this build, so there is no page of it to take; a page written by hand would show a builder's draft, not what the landing makes, so the proof is the next real landing with a repaired conflict.
4. When Lem cannot be sure what the old page was made from (no page was made for the commit proposed before, or Lem kept no trustworthy record of what it tells), or the newest commit came from no repair of a conflict, the builder makes the whole page, as today, and the pull request's text says nothing of a kept page.
   1. Pull request 340 was opened by Lem 0.4.31 at `ccc333`, which kept no record of what its page tells.
   2. A builder repairs a conflict; the newest commit is `ddd444`.
   3. Lem names no old page to the builder, the builder makes the whole page of `ddd444`, and the text of 340 has no line on a kept page.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_page_kept.py` in `tests/unit/landing/test_page_kept.py`, `tests/unit/landing/kept_facts.py`
5. Near the top of the pull request's text, one line says that the page carries over from the commit proposed before, that a conflict with the base in the files it names was repaired in between, and which parts of the page were made again.
   1. The text of 412 at `bbb222` says: "The page carries over from `aaa111`: a conflict with the base in `src/shop/export.py` and `tests/unit/test_export.py` was repaired in between, and the proof of criterion 3, what is still open, Today and After and the files were made again."
   - no test: a line of the pull request's text that says which parts of the page were made again after a repair; it tells no check, proof or decision and changes no verdict, so it reaches no topic and no compatibility rule. No picture: the line is in the text of a pull request only after a real landing repaired a conflict, and no such landing ran in this build; the review's run of `pr_page.line_of` on a page record with the new keys printed the line of the case, word for word, and stands in its place.
6. Lem's merge agent reads the repaired commit exactly when it does today: this change adds no read and drops none.
   1. Proposed pull request 412, repaired at `bbb222`, gets the read it gets today.
   2. Pull request 413, whose merge the owner approved and which is not careful, is repaired; it stays the owner's merge with no new read, by his ruling.
   - no test: the change keeps behavior; the suite holds it.
7. The pages and the landing records that Lem 0.4.31 saved still read in this release, and a page and its record that this release makes from an old page read in Lem 0.4.31 as an ordinary page of its own commit.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_page_kept_step.py` in `tests/unit/landing/test_page_kept_step.py`, `tests/unit/landing/kept_facts.py`, `tests/unit/landing/test_page_stands.py`, `tests/unit/landing/test_page_stands_fresh.py`

## How it works

The step `explainer` decides, before it names a builder, what the builder starts from.

```mermaid
flowchart TD
  A["The landing needs a page for the newest commit"] --> B{"Does the page of the commit proposed before stand, after a clean rebase?"}
  B -->|"yes"| S["Lem copies that page, with no builder"]
  B -->|"no"| C{"Did a builder repair a conflict since that commit was proposed?"}
  C -->|"no"| W["A builder makes the whole page"]
  C -->|"yes"| D{"Did Lem keep what the old page was made from?"}
  D -->|"no"| W
  D -->|"yes"| K["A builder starts from the old page, makes again the touched parts and adds the part on the repair"]
  K --> P["The pull request says which parts were made again"]
```

## Tasks

1. **The rule of the touched parts** (criteria 2 and 4; tests first: the rule takes facts and returns a result, and a red unit case tells the builder what to make). A pure function in `src/lem/model/landing/` (a new module beside `page_stands.py`) that takes the tip proposed before, its page record, the tip now, whether only commits that add filed items join `Resolution.after` to the tip now (`World.items_from`, as `model/landing/resolution.tip_carries` reads it), the landing's resolution of a conflict (`records/landing/start.Resolution`: its files, its tips before and after), the files Lem rebuilt in it (`Landing.rebuilt`, with `Rebuilt.beside`), the paths that both the change and the base touched since the old proposal (below), whether the page the old page was first made from (`Page.first()`) has its own kept copy, the kept copy of the old page's lines and notes with the first line that names their tip and round, the lines and the notes now, the landing's reviews, the criteria with the files of each test (`records/criterion.CriterionTest.files`), and the owner's look the old page and a page now open with (`Page.since`, `explainer_round.Seen.since`); and gives either the parts to make again with the conflict files (below), or the cause why the builder makes the whole page. It reads no git and no file.

   The causes of a whole page (criterion 4), the first that holds:
   - no page made for the tip proposed before;
   - no resolution, or one that is no repair of the tip proposed before: `Resolution.before` is not that tip, or `Resolution.after` is still `before` (a resolution that waits), as `resolution.tip_carries` asks (question 4);
   - a commit after the repair that is not a filed item: the tip now is not `Resolution.after`, and item-only history does not join them (a fix of a review of the repair, `stages/conflict.md`), since the old page and the repair's files do not tell that commit (question 4);
   - no builder's repair: each file of the resolution is one Lem rebuilt in the move that made it, or written beside one (`pr_rebuilt.resolved` tells the same two apart; question 9);
   - no lines Lem can trust: the old page's own kept copy, `explainer/OLDTIP/lines.md` under the first line that names its tip and round, and its kept notes, never the drafts' file of Lem 0.4.31 that `page_stands.lines_of` takes for a page that stands; and for a copy of a page (`Page.copied_from`), only when the page it was first made from has its own kept copy too, since a copy of a page of Lem 0.4.31 keeps the notes of the moment of the copy beside a page made from older ones (`explainer_kept.copied`, `page_stands.noted`; question 5).

   Two lists of files (question 2, the ladder's pick at the gate):
   - the conflict files: the files of the resolution, less those Lem rebuilt in the move that made it and those written beside them (`Based.rebuilt` of the move whose tip is `Resolution.after`, with `Rebuilt.beside`, as `pr_rebuilt.by_lem` and `pr_rebuilt.resolved` read them; never `Landing.rebuilt`, which sums the rebuilds of every round). They are the files "The repair" tells (criterion 3) and the pull request's line names (criterion 5). When none is left, the resolution is Lem's rebuild only and the page is whole (above);
   - the touched files: the conflict files, and each path that both the change and the base touched since the old proposal: a path of git's `diff_stat` from `Proposed.base` to `Resolution.base` that is also a path of the change before (`Proposed.base` to the tip proposed before) or of the change now (`Resolution.base` to the tip now). They serve only to make a criterion's proof again (criterion 2). `Resolution.files` holds git's stops (the first stop and the conflicts of the merge of the tip before onto the base, `base_after.resolved_files`), and a stop of a later commit that cancels out at the tip is not in it; git can change a file in a rebase only where both sides touched it, so the overlap holds every such file, and a path git merged with no stop only makes one proof again. The builder's own edit is not git's: the touched files also take each path whose content at `Resolution.after` differs from the tip proposed before while the base's diff does not name it, and each path of the base's diff that the change now (`Resolution.base` to `Resolution.after`) touches and the change before did not, since a rebase that does not stop never makes the change touch a new path; both less the resolution's files and Lem's rebuilds (a test file the builder edited so that the checks pass, the change's own or one the base added; `model/landing/repair_edits.py`), and "The repair" tells those files too, beside the conflict files (review 1, must-fix 1; review 2, must-fix 1).

   The parts, as the page's builder makes them (`skills/lem/prompts/landing-explainer.md`, step 1), and when each is touched (questions 7 and 8):
   - the verdict, the checks line: when their part of the lines (`explainer_given.VERDICT`, `CHECKS`) differs;
   - each criterion, one by one: the part `CRITERIA` splits into one block per criterion, each from its first line `N. ` at the start of a line (`pr_criteria.criterion_lines`), and a criterion is touched when its block differs, or when a file of one of its tests is a touched file (below);
   - each decision: when the part `DECISIONS` or `HIS` differs, or the notes read otherwise (`page_seen.flat`), since the builder copies the notes' `## Decisions` into it;
   - what is still open: when the part `OPEN` differs, the notes read otherwise, or a review attempt came after the old page;
   - what changed since your last look: when a page now opens with a look;
   - Today and After, and the files: always;
   - the part on the repair: always added.
2. **The step `explainer` gives the builder the old page** (criteria 1, 3, 4, 7; tests after: where the facts are gathered decides where the cases go). In `src/lem/app/landing/explainer_round.py` and the module that gathers the facts (as `explainer_stands.py` does for a page that stands): when no page stands and the rule of task 1 gives parts, the brief (`explainer_said.Owed`, `explainer_told.round_builder`) names the old page's Markdown version, the parts to make again, the conflict files, the `git range-diff` command from the old change to the new one for those files, and the `git log` command of the base's commits that touched them since the old base (`Proposed.base` to `Resolution.base`). `--made` writes the page record with new keys beside the old ones that name the tip the page started from, the parts made again and the conflict files (`records/landing/explainer.Page`, the two-release rule; question 11). `skills/lem/prompts/landing-explainer.md` gets the part "A page after a repair": start from the old page's Markdown version, copy each part the brief does not name word for word, make each named part again from the brief, write the part "The repair" from the two commands (each file with its own one or two lines on what the resolution kept of each side, and the base's commits by their subjects and short hashes), put "What changed since your last look" first when the brief names a look, and take a new picture. The old page's "Check your read" is never copied: its questions and answers are the merge agent's, of its read of the old tip, and a read of the new tip puts its own on the page (`read_questions.revised`, `merge_questions.edited`; question 6). On the fast track, when the brief names the early page's draft too, the named parts take what "On the fast track" says (Today and After and the files from the draft where the diff to the tip bears them out), and each part the brief does not name still comes from the old page (question 10). A whole page (criterion 4) writes none of the new keys, so the pull request's text tells of no kept page.
3. **The pull request says it** (criterion 5; tests after: the text's shape decides its case). `src/lem/app/landing/pr_page.py` gives one more line, from the page record of the proposed tip, beside its two lines of a clean rebase: the page carries over from the old tip, a conflict with the base in the files it names (the conflict files of the record, task 2) was repaired in between, and which parts were made again, in the owner's words (the `PARTS` of that module, and words for a proof, the notes, the review, his last look, Today and After and the files).
4. **The documents** (writer). `skills/lem/stages/land.md`, the step of the explainer page, and `docs/pull-request.md` where they say what a page after a rebase with a conflict holds.

## Decisions of the plan

- **The touched parts are found by Lem, not judged by the builder.** The lines Lem gives a page builder hold the verdict, the checks line, each criterion with its proof and each decision, word for word (`explainer_given.text_of`), and `--made` keeps a copy beside each page since 419ded4da (`explainer_kept.kept_at_made`). A part whose text is the same in both copies tells the same claim, so a kept part cannot hold a proof or a decision of the old commit. A builder's judgment of what a repair touched would be the one place a stale proof could pass.
- **Today and After and the files are always made again** (decision 9, the experts): the fold of the files is read from the diff, which a repair changes, and no record ties Today and After to a file, so "when the repair changed a file it tells of" would be the builder's judgment, which the decision above keeps out.
- **A proof is touched by its test's files too** (decision 9): a proof line holds the command and its outcome and no file (`pr_criteria.py:138`), so a repair of the test's own file leaves it word for word the same.
- **The merge agent's reads stay as they are** (decision 10, the experts): a proposed task gets the read it gets today, an approved merge of the owner stays his with no new read (his rulings), and a request that is not careful may carry a read past a clean read of the resolution (`model/landing/resolution.py`); this task changes nothing there (criterion 6).
- **A repair of a red check is out of this task.** The ask names a conflict; a red check's repair changes the change by the builder's own judgment, which the page then tells whole.
- **A feature makes the whole page after a conflict, as today; a part keeps its page like any task** (question 3, the ladder's pick at the gate, decision 15). The feature itself, the task its parts land into, merges its base (`model/landing/base.py:decide`, with `World.feature` set), and a conflict of that merge writes no `Resolution` (`app/landing/base_merge.merged_in` raises `feature_said.merge_conflict`), so Lem cannot tell what its repair touched, and the outcome says that then "it makes the whole page, as today" (`task.md`); task 1's cause "no resolution" gives it the whole page with no rule of its own. A part has no `World.feature` (`app/tasks/parts.py:of` skips a task with `part_of`), rebases onto its feature with a `Resolution` on a conflict, and keeps its page by task 1. A record of a feature's repair is out of this task.
- **Two lists of files: the conflict files tell, the touched files make proofs again** (question 2, the ladder's pick at the gate, decision 16). The conflict files (the resolution's, less Lem's rebuilds of the move that made it, `pr_rebuilt.by_lem`) are what "The repair" tells and the pull request's line names, so no path git merged with no stop is called a conflict (criteria 3 and 5); the touched files add each path both sides touched since the old proposal and serve only the proofs, so a stop that cancels out at the tip still makes its proof again (criterion 2). One list served all three before; the gate found that each single list breaks one of criteria 2, 3 and 5.
- **The trust of a kept page is stricter than that of a page that stands** (question 5). A page that stands is copied whole, so a part it got wrong was wrong before; a kept part is copied beside parts made from new inputs, so the rule trusts only a page's own kept copy, and the pages of Lem 0.4.31 and their copies make the whole page (criterion 4, "no trustworthy record of what it tells").

## What it will not verify

- The real saving: the review's 689 turns are an unmeasured estimate, and this task measures none.
- That the builder copies each kept part word for word: the drafts' check of `--made` holds the verdict, the checks line and the decisions taken for the owner word for word (`explainer_held.py`), as today; the other kept parts rest on the builder's prompt.

## Plan talk

Who argued the plan:

- the reviewer: Codex, gpt-6.3-astra at high, as its pane's status line showed ("GPT 6.3 Astra high"), on the seat `codex/gpt-6.3-astra:high` from `.lem/settings.toml`; another family than the defender's;
- the defender: Claude Code, Opus 5.5 at high, as its pane's status line showed.

The say-back agreed with the criteria and with the code (`page_stands.py`, `explainer_kept.py`, `explainer_held.py`), so there is no question 1. Four turns, ten questions, all repaired in c3803e048; eight settled, two closed as design choices.

The list, as the reviewer gave it:

2. **The repair's files.** `Resolution.files` holds only git's stops (the first stop and the conflicts of the merge of the tip before onto the base, `base_after.resolved_files`), and misses a stop of a later commit that cancels out at the tip. Repaired: the repair's files also take each path that both the change and the base touched since the old proposal. Held again, at the cause: the overlap names a path git merged cleanly as a conflict in the pull request's line (criterion 5); the exclusion of Lem's rebuilds reads `Landing.rebuilt`, which keeps the rebuilds of every round, where `pr_rebuilt.by_lem` reads `Based.rebuilt` of the move whose tip is `Resolution.after`; and a reverse case (an edit and its restore across two commits, both net diffs without the path), which the defender refuted: the path is then the base's at the tip now, and a proof line is Lem's line from the checks on the tip now (`pr_criteria.proof_lines`). A design choice: the ladder settled it at the gate (checkable by the approved criteria), decision 16, with C, two lists of files; it is in task 1 and under "Decisions of the plan".
3. **A feature's merge.** A feature's branch merges its base, and its conflict writes no `Resolution` (`base_merge.merged_in`). Repaired with a decision line that gives the whole page. Held again, at the cause: the line names "a part of a feature", but a part rebases onto the feature branch (`parts.of` skips a task with `part_of`, `base.py:decide`), and only the feature itself merges its base. A design choice: the ladder settled it at the gate (checkable by the code and the outcome), decision 15, with C, the line names the feature; it is under "Decisions of the plan".
4. **A commit after the repair.** Settled: the rule takes the tip now and gives parts only when it is `Resolution.after` or item-only history joins them, and when `Resolution.before` is the tip proposed before (`resolution.tip_carries`, `item_carry.chain`); settled by the two, not checked by the review.
5. **The trust of the notes.** Settled: only a page's own kept copy is trusted, never the drafts of Lem 0.4.31, and a copy only when its first page has its own kept copy (`explainer_kept.copied` carries `Page.first()`); settled by the two, not checked by the review.
6. **"Check your read".** Settled: the builder never copies the old page's pairs (`read_questions.revised`); settled by the two, not checked by the review.
7. **One heading for every criterion.** Settled: the criteria part splits into one block per criterion by its unindented first line `N. ` (`pr_criteria.criterion_lines`); settled by the two, not checked by the review.
8. **The notes' decisions.** Settled: notes that read otherwise touch "Each decision" and "What is still open" (`landing-explainer.md`, step 1); settled by the two, not checked by the review.
9. **Lem's rebuilds.** Settled, same decision as 2: the files Lem rebuilt leave the repair's files, and a resolution of rebuilt files only gives the whole page; its source of the rebuilds is part of the design choice of question 2.
10. **The early draft after a repair.** Settled: the early draft serves only the named parts it may give; each other part comes from the old page; settled by the two, not checked by the review.
11. **The files of the pull request's line.** Settled: the page record keeps the repair's files beside the old keys, and task 3 reads them (`pr_results.decision_end`); settled by the two, not checked by the review.

Mechanisms a repair added:

- question 4, a guard on the tip now: sits on the decision "task 1 takes the proposed tip and the resolution", which rested on the planner's choice and which it changed, with the cite `model/landing/resolution.tip_carries`; at the cause.
- question 5, a guard on the trust of a kept page: sits on "the same trust as `page_stands.lines_of`", the planner's choice, which it changed, resting on criterion 4; at the cause.
- question 9, an exclusion of Lem's rebuilds: sits on "the repair's files are `Resolution.files`", the decision of question 2.

Raised after the first turn: none. Additions refused as unpriced: none.

What changed in the plan, by task:

- Task 1: the causes of a whole page (questions 4, 5, 9), the repair's files (questions 2, 9), and each page part with when it is touched (questions 7, 8).
- Task 2: the page record keeps the repair's files (question 11); "Check your read" is never copied (question 6); the early draft serves only the named parts (question 10).
- Task 3: the files of the line come from the page record (question 11).
- Decisions of the plan: a feature's merge makes the whole page (question 3); the trust of a kept page is stricter than that of a page that stands (question 5).
