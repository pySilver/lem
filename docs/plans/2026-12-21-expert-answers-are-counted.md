# Count the experts who answered in each line that says who settled a decision

careful: yes, because task 2 works beside the words whose digest holds the owner's approval of a merge, and a defect there could end an approval of his or let one stand that should not ("The landing lets through a change that should not land: ... one a person should merge").

## Acceptance criteria

Size: full, because the words of a decision reach the squash commit, the merge agent's facts, the board and the pull request, and the reasons of a not-green pull request also hold the owner's standing approval of a merge.

1. Each line that says who settled an expert decision counts the experts who actually answered it, and an older decision with no saved answers counts the experts named for it; for example, decision 4, answered by Fable and Astra, reads "by two experts" in the squash commit.
   1. Decision 4 goes to the experts, and the task's record names only one expert for it.
   2. Fable and Astra both answer it, and both pick "keep the old key".
   3. The line of decision 4 in the squash commit says "by two experts".
   4. The record names two experts for decision 5, and only Astra answers it: its line says "by one expert".
   5. Decision 6 comes from an older release, with no saved answers and one expert named: its line says "by one expert".
   - no test: the number of experts in a line's words reaches no topic: the record, the verdict and who merges stay the same. No picture: the builders' sandbox lets no board listen on a loopback port (`bind` fails with `Operation not permitted`) and starts no browser (Playwright's Chromium stops at its Mach port check-in, `Permission denied (1100)`); the evidence is the run of review 1 (`reviews/review-1.md` of the task directory), which printed the squash lines of decisions 4, 5 and 6 and the board's line of decision 5, and the board's lines of decisions 4 and 5 at the base and on the branch in `reports/01-lines-count-answers.md` there. It shows the words, not the layout.
2. In the squash commit, two answers of one known model family read "by two experts of one model family", and an answer whose family is not known never counts as the same family, so the line reads only "by two experts": two Claude answers to decision 7 read the first way, and one Claude answer with one answer of an unknown family reads the second way.
   - no test: the words "of one model family" in the squash line reach no topic: the verdict reads the families by itself (`experts.settled`), and no line is removed
3. Where the project's settings say `branch.one_lab = "owner"`, the merge agent's facts, the board's reasons and the pull request's reasons give the same number of experts as the squash commit, the number who answered, and the pull request names the model family of a decision once: decision 7, where two Claude experts chose the same option, reads "by two experts" in each reason, decision 5, which names two experts and only one answered, reads "by one expert", and decision 7's row in the pull request names its model family once.
   - no test: the number of experts in a reason's words reaches no topic: the verdict, the reasons on record and who merges stay the same. No picture: as for criterion 1, no board listens and no browser starts in the builders' sandbox; the evidence is the same run of review 1, which printed the reasons of decisions 5 and 7 from the merge agent's facts, the board and the pull request, at the base and at the tip, and decision 7's row in the pull request.
4. Where the project's settings say `branch.one_lab = "owner"`, a decision where two experts of one model family chose the same option still leaves the merge to the owner: with two Claude answers to decision 7, the pull request is not green, and its reason names decision 7 and says that no two model families settled it.
   - no test: the change keeps behavior; the suite holds it. No picture: as for criterion 1, no board listens and no browser starts in the builders' sandbox; the evidence is the same run of review 1, which printed the request as not green, the reason that names decision 7, and the owner as the one who merges.
5. The owner's approval of a merge under an earlier release still stands after the update when only the number of experts in its reasons changed, and what ended such an approval before the update still ends it: his approval of a pull request proposed by Lem 0.4.8 stands after the update, and it ends when the question of its decision 1 changes.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/landing/test_green.py` in `tests/unit/landing/test_green.py`

## How it works

A reason has two readers. The owner's approval of a merge holds a digest of its words, and a person reads the words. The digest keeps the words of today; only what is shown changes.

```mermaid
flowchart TD
  A["A decision of the experts"] --> B["The words of today, counted by the experts named"]
  A --> C["The shown words, counted by the answers saved"]
  B --> D["The saved proposal and the digest of the owner's approval"]
  D --> E["An approval of Lem 0.4.8 still stands"]
  C --> F["The squash commit"]
  C --> G["The board, the pull request, the merge agent's facts, the Inbox"]
```

1. Lem 0.4.8 proposed a pull request whose decision 1 names two experts, and one answered.
2. Its saved reason says "by the experts", and the owner approved the merge with that reason.
3. After the update the saved reason and its digest stay as they are, so the approval stands.
4. The board shows the same reason with "by one expert".

## Rules and their places

Found with `rg` for `taken_by`, `advisers`, `answered.count`, `change_why`, `ONE_FAMILY`, `reasons_now`, `.reasons`, `reasons_digest`, `not_green` and "expert" over `src/lem`, and by the callers of each.

- **A line that says how many experts settled a decision counts the saved answers, else the experts named.** With neither on record it says "the experts", with no number. Task 1 owns it:
  - `model/landing/merge_decided.py`, `line`: the squash commit, with "of one model family" for two or more answers that all name one known family;
  - `app/landing/pr_changes.py`, `change_line`, through `model/landing/green_words.py`, `change_why`: a changed criterion in the pull request's details;
  - `app/landing/pr_feature.py`, `not_split`: who chose one pull request;
  - `model/landing/stop_list.py`, `reason_of`, for a decision: the reasons at the review's stop, in the session (`app/landing/review_stop.py`, `told`) and the Inbox (`addons/inbox/stop_parts.py`, `others`);
  - the board's lines of one decision: `board/views/criteria/says.py`, `past_of`, `settled_of` and `how_who`, where the experts took it, and `board/views/activity/tell_decisions.py`, `taken`. They say "the experts" or "the expert models" also when one answered; they take the count ("by one expert"). The overview (`settled_of`) says "two experts chose it" and not "settled it": under `branch.one_lab = "owner"` two answers of one family settle nothing, and the same line says that the decision makes the pull request not green;
  - `board/views/criteria/glance.py`, `decisions_step`, the summary of the decisions taken for the owner: the count when the experts took exactly one of the listed decisions ("by the agent, one expert"), and "the experts" when they took more;
  - `board/views/criteria/picked.py`, `said`: "both" only for two answers, and the count for more, also in the words for a seat that gave none. `lem experts brief --seat` takes three seats, though no record here has three answers.
  - `app/landing/pr_decisions.py`, `who`, for an older decision with no saved answers: the experts named, as the squash commit says it. Its row with answers on record is right already and stays: it counts them after "by the experts".
  - Left alone: the words for a level that only answered ("the experts answered it") do not say who settled it.
- **The words that enter the approval digest stay byte for byte.** `green_owner.decided`, `green_words.taken_by` and `green.changed_words` make them. `propose.made` writes them into `Proposed.reasons`, also of a new proposal after the update, and `stop_list.made` into the stop's list. `merge_texts.reasons_now`, `holds` and `seen`, and `merge_approval.granted`, `stands`, `judgment` and `moved` hold and compare them: a new proposal with other words ends an old approval at its carry (`moved`), though `stands` still holds on the old record. No task changes what they give.
- **Each place that shows a reason shows it with the counted words.** Task 2 owns it, with one function in `model/landing` that takes the record and the words of the reasons and gives the shown words: for each expert decision, and each changed criterion that an expert decision led to, the words of today are replaced by the same words with the count of the answers. It builds the whole line again as today's code writes it (`green_owner.decided`, `green.changed_words`) and replaces a saved line only when the two are equal, before a reader makes the line flat. Any other line stays as it is: a reason an older release worded another way, and a lead's reason that quotes a decision's words. The places:
  - the merge agent's facts: `app/landing/merge_facts.py`, `not_green`, and `listed_of` for the reasons of a stop;
  - the review's stop, in the session and the Inbox: `model/landing/stop_list.py`, `reason_of`, for a changed criterion, whose saved text it gives as it is;
  - the board: `board/views/reasons.py`, `reasons`; `board/views/marks.py`, `verdict`;
  - the pull request: `app/landing/pr_head.py`, `verdict`; and the merge page's lines, `app/landing/explainer_open.py`, `reasons_of`, so that the page and the pull request agree. `model/landing/page_stands.py`, `told`, compares these lines at a clean rebase (the decision on the merge page, below);
  - what `propose` prints: `app/landing/propose_made.py`, `given`;
  - the board's activity and timeline: `board/views/activity/journal_told.py`, `told_of`, which has the record, for `tell_landing.not_green`. So an entry from before the update is counted too;
  - the Inbox's merge question, `addons/inbox/merge_reasons.py`, `not_green`, after its comparison of the saved and the new words; and `lem waiting`, `app/owner/briefs.py`, `pull_entry`.
  - Readers that only count the reasons or look for `decision N ` at a line's start (`criteria/says.py`, `panel/important.py`, `panel/verdict.py`, `checks/glance.py`, `checks/reviews.py`, `timeline/marks.py`) need no change.

## Tasks

1. **The lines that name who settled a decision count the answers** (criteria 1 and 2). The places of the first rule, with one function for the counted words beside `green_words.taken_by`, which stays for the digest. Files: `src/lem/model/landing/green_words.py`, `merge_decided.py`, `stop_list.py`, `src/lem/app/landing/pr_changes.py`, `pr_feature.py`, `src/lem/board/views/criteria/says.py`, `glance.py`, `picked.py`, `src/lem/board/views/activity/tell_decisions.py`, and the docstrings the change makes false (`pr_decisions.who`, `model/decisions/answered.py`). Proof: the squash line of decisions 4, 5, 6 and 7 of the criteria, and of a Claude answer with an unknown one; and the board's lines of decisions 4 and 5, and of a decision with three answers; and the summary step with decision 5 alone, and with it beside a decision of the lead's. Tests after: the words are a table of rows on functions whose names the code decides.
2. **Each place that shows a reason shows the counted words, and the digest keeps its own** (criteria 3, 4 and 5). The places of the third rule. Files: one new module in `src/lem/model/landing/`, and the files the rule lists. Proof of criterion 5: both rows of the approval test of `tests/unit/landing/test_green.py` with their fixed digests. The old approval stands with no world, the default world and the `owner` world. It also moves to a new proposal of the same change that this branch makes (`propose.made`, then `merge_approval.moved` with `carried=True`). A changed question ends it with `merge_approval_keys.WORDS`. Proof of criteria 3 and 4: one table in the builder's report, made by the worktree's own code with `branch.one_lab = "owner"`, with decision 5 (two experts named, one answer) and decision 7 (two Claude answers) down, and the merge facts (`merge_facts.facts_of`), the board's reasons (`reasons.reasons`), the pull request's verdict (`pr_head.verdict`) and its decision row (`pr_decisions.line_of`) across. Each reason says "by one expert" for 5 and "by two experts" for 7, and the row of 7 names "claude" once. Tests first: the test of criterion 5 calls functions the base has (`merge_approval.stands` and `moved`, `propose.made`, the board's `reasons.reasons`).

No documentation task: `rg` for "one expert", "two experts" and "by the experts" over `docs/`, `README.md`, `landing/`, `skills/` and `agents/` finds no sentence that the change makes false.

## Plan talk

The reviewer: Codex, GPT 6.3 Astra at high effort. The defender: Claude Code, Opus 5.6 at high effort. Both are as the status lines of their panes showed them, and they are two model families. The talk had 4 turns. The reviewer read the plan at a814b00b3, and the repairs are in 13d98e526. The say-back agreed with the criteria and the code, so there is no question 1.

1. No question: no paragraph was wrong.
2. Rule 2 missed `propose.made`, and the proof of criterion 5 missed the carry of an old approval to a new proposal. Closed: `merge_approval.moved` ends the approval when only the new proposal has other words. Both agents ran it in memory. Settled by the two, not checked by the review. For the tester: the carry case needs the `owner` world. With the default world `propose.made` takes "agent" and drops the reason, so `merge_texts.seen` fails correctly.
3. A pull request that is open at the update keeps its old count on GitHub. Closed: `merge_notes.body_of` leaves the verdict in place, and the plan says so as a decision. Settled by the two, not checked by the review.
4. A merge page from before the update is made again after a clean rebase. Closed: `page_stands.told`, `explainer_end.stands_now` and `front_round.takes`; the plan takes that cost as a decision. Settled by the two, not checked by the review.
5. The review's stop shows a changed criterion's saved words (`stop_list.reason_of`). The place is in the plan now. How a line is matched closed as a design choice:
   - the plan's design: replace the decision's own words inside the line. Its reason was that the words after them can change;
   - against it: no expert decision gets those words, since only the owner's help on a breaker has an ask (`model/asks/change_ask.py`, `helped`). A lead's reason that quotes the same words would be changed by mistake (`green.changed_words`);
   - the pick: the whole line, built again and compared (decision 6, by the gate). The third rule holds it.
6. The board's lines of one decision named "the experts" with no count. They are in rule 1 now. One line closed as a design choice:
   - the plan's design: leave `board/views/criteria/glance.py`, `decisions_step`, out, since it lists the levels of several decisions;
   - against it: with one decision on record it says "1 decision taken for you" and "by the experts", which is a line of one decision (criterion 1, "Each line");
   - the pick: it says the count when the experts took exactly one of the listed decisions (decision 5, by the gate). The first rule and task 1 hold it.
7. `picked.said` said "both" for three answers. Closed: `addons/experts/seats.py`, `chosen`, takes three seats. Settled by the two, not checked by the review.
8. A journal entry from before the update showed the old count. Closed, at the cause: `journal_told.told_of` has the record. Settled by the two, not checked by the review.
9. No proof showed decisions 5 and 7 in each place. Closed: one table in task 2's proof. Settled by the two, not checked by the review.

- **Mechanisms added by a repair:** none. Two repairs changed a decision of the plan: question 5 (the reviewer's word: at the cause) and question 8 (at the cause).
- **Raised, not argued:** with no experts named and no answers on record, `board/views/criteria/picked.py`, `names`, supplies Fable and Astra, and `story.options_of` shows both on the option taken.
- **Additions refused as unpriced:** none.
- **What changed:** task 1 got the board's lines (questions 6 and 7). Task 2 got the stop's changed criterion (5), the activity's reader in place of the journal's writer (8), and its two proofs (2 and 9). The decisions got the text on GitHub (3), the merge page (4), the journal (8) and the two breaks of the test (2).

## Decisions

- **The shown words are made at each reader from the record, and no key is added to the proposal.** A second list of words in `Proposed` would be a new key of a record, which takes two releases, and would leave the open proposals of today with the false count. It rests on `green_owner.decided` being a function of the decision alone.
- **A saved line is corrected only when it is equal to the line today's code writes** (decision 6). The words of the reasons that name a decision of the experts are the same in Lem 0.4.8 and now, read in `green_owner.py` and `green_words.py` of the tag v0.4.8. No such line gets the words of a waiting answer: only the owner's help on a breaker has an ask (`model/asks/change_ask.py`, `helped`).
- **The pull request's decision row keeps "by the experts: 2 answers of one model family (claude)".** It counts already, and names the family once.
- **The journal keeps the words of today, and its reader shows the counted ones**, as every other reader does. So the entries from before the update are right on the board too.
- **The text of a pull request on GitHub is written at its proposal.** One that is open at the update keeps its old count until its next round proposes it again; the board and the merge agent's facts say the right count at once. No edit of GitHub is added: of the 175 expert decisions in this Mac's task records (counted 2026-12-22), none names two experts with one answer, and the 94 that name one and have two answers changed no merge reason (the request's replay).
- **An older decision that names two experts and has no saved answers can show two rows in a pull request that is open at the update.** Its row on GitHub says "by the experts", and the merge adds each row the text does not hold (`merge_picks.missing`). Nothing is added for it: none of the 175 expert decisions in the 379 task records of this Mac has no saved answers (counted 2026-12-22).
- **A merge page made before the update is made again when a count in its reasons changed.** The next clean rebase of that pull request finds other lines (`page_stands.told`), so the task's session makes one new page and the board's server does not take that step. It happens once for such a pull request. A page that kept the old count would say another number than its pull request, and `page_stands` exists to stop that.
- **The tests.** Criterion 5 reaches the compatibility rule, so it gets one test. The criterion speaks of a case where the number of experts in the reasons changed and the approval still stands. On the base that number does not change, so the test fails there on the first half: the board's reason still says "by the experts" for one answer. The second half, the approval, holds on the base too, so that failure does not prove it. The tester proves it in its probe with two breaks, and the case with two seats and one answer has to fail on each (the case with one seat says "one expert" either way, and holds the digest and the changed question): `green_words.taken_by` counts the answers (`stands` fails), and `propose.made` alone writes the counted words (`moved` fails). Criterion 4 keeps today's behavior, which `test_each_decision_keeps_it_green_by_the_one_lab_setting_or_not` holds. The false count of criteria 1 to 3 is silent but reaches no topic, as I read them; the tester judges each by rule 2.
- **The suite is at its budget**, 1,181 of 1,181 test functions. A new function needs one removed that the rules of a test give no place, with its line under `## The bar`, or a row in a table that exists.

## What it will not verify

- The merge agent's reading of the new words in a real review: the installed Lem writes the merge brief of this pull request, with the old words. Task 2's proof shows the facts that the worktree's code makes; the first merge after an update shows a real one.
- Records of this Mac with no saved answers: criterion 1's decision 6 stands for them.

## The bar

- tests/unit/landing/test_green.py: 1 test removed, `test_a_shape_is_optional_when_the_settings_make_the_change_careful` compared two whole sentences. Its rule, that an edit of the settings is careful with no shape too, is now the row `c008-settings-no-shape` of `tests/unit/landing/green/test_green.py`. In `tests/unit/landing/test_review.py`, `test_every_edit_of_lem_s_own_settings_is_careful_by_this_code` holds the first reason by its words `does not read as TOML`, and `test_a_commit_of_one_machine_s_own_settings_is_careful_and_says_how` holds the second by its opening words. No test holds the end of either sentence, nor an edit of both files in one change.
