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
2. In the squash commit, two answers of one known model family read "by two experts of one model family", and an answer whose family is not known never counts as the same family, so the line reads only "by two experts": two Claude answers to decision 7 read the first way, and one Claude answer with one answer of an unknown family reads the second way.
3. Where the project's settings say `branch.one_lab = "owner"`, the merge agent's facts, the board's reasons and the pull request's reasons give the same number of experts as the squash commit, the number who answered, and the pull request names the model family of a decision once: decision 7, where two Claude experts chose the same option, reads "by two experts" in each reason, decision 5, which names two experts and only one answered, reads "by one expert", and decision 7's row in the pull request names its model family once.
4. Where the project's settings say `branch.one_lab = "owner"`, a decision where two experts of one model family chose the same option still leaves the merge to the owner: with two Claude answers to decision 7, the pull request is not green, and its reason names decision 7 and says that no two model families settled it.
5. The owner's approval of a merge under an earlier release still stands after the update when only the number of experts in its reasons changed, and what ended such an approval before the update still ends it: his approval of a pull request proposed by Lem 0.4.8 stands after the update, and it ends when the question of its decision 1 changes.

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

- **A line that says how many experts settled a decision counts the saved answers, else the experts named.** Task 1 owns it:
  - `model/landing/merge_decided.py`, `line`: the squash commit, with "of one model family" for two or more answers that all name one known family;
  - `app/landing/pr_changes.py`, `change_line`, through `model/landing/green_words.py`, `change_why`: a changed criterion in the pull request's details;
  - `app/landing/pr_feature.py`, `not_split`: who chose one pull request;
  - `model/landing/stop_list.py`, `reason_of`: the reasons at the review's stop, in the session and the Inbox.
  - Already right, and left alone: `app/landing/pr_decisions.py`, `who`, and `board/views/criteria/picked.py`. The board's words "by the experts" (`criteria/says.py`, `activity/tell_decisions.py`) name no number.
- **The words that enter the approval digest stay byte for byte.** `green_owner.decided`, `green_words.taken_by` and `green.changed_words` make them; `Proposed.reasons`, `merge_texts.reasons_now`, `holds` and `seen`, and `merge_approval.granted` hold and compare them. No task changes what they give.
- **Each place that shows a reason shows it with the counted words.** Task 2 owns it, with one function in `model/landing` that takes the record and the words of the reasons and gives the shown words: for each expert decision, and each changed criterion that an expert decision led to, the words of today are replaced by the same words with the count of the answers. A line it does not know stays as it is, so a reason an older release worded another way is never lost. The places:
  - the merge agent's facts: `app/landing/merge_facts.py`, `not_green`, and `listed_of` for the reasons of a stop;
  - the board: `board/views/reasons.py`, `reasons`; `board/views/marks.py`, `verdict`;
  - the pull request: `app/landing/pr_head.py`, `verdict`; and the merge page's lines, `app/landing/explainer_open.py`, `reasons_of`, so that the page and the pull request agree;
  - what `propose` prints and writes in the journal: `app/landing/propose_made.py`, `given` and the `ProposalNoted` and `NotGreen` entries of `opened`, which `board/views/activity/tell_landing.py` shows;
  - the Inbox's merge question, `addons/inbox/merge_reasons.py`, `not_green`, after its comparison of the saved and the new words; and `lem waiting`, `app/owner/briefs.py`, `pull_entry`.
  - Readers that only count the reasons or look for `decision N ` at a line's start (`criteria/says.py`, `panel/important.py`, `panel/verdict.py`, `checks/glance.py`, `checks/reviews.py`, `timeline/marks.py`) need no change.

## Tasks

1. **The lines that name who settled a decision count the answers** (criteria 1 and 2). The four places of the first rule, with one function for the counted words beside `green_words.taken_by`, which stays for the digest. Files: `src/lem/model/landing/green_words.py`, `merge_decided.py`, `stop_list.py`, `src/lem/app/landing/pr_changes.py`, `pr_feature.py`, and the docstrings the change makes false (`pr_decisions.who`, `model/decisions/answered.py`). Proof: the squash line of decisions 4, 5, 6 and 7 of the criteria, and of a Claude answer with an unknown one. Tests after: the words are a table of rows on functions whose names the code decides.
2. **Each place that shows a reason shows the counted words, and the digest keeps its own** (criteria 3, 4 and 5). The places of the third rule. Files: one new module in `src/lem/model/landing/`, and the files the rule lists. Proof: both `OLD_CASES` of `tests/unit/landing/test_green.py` with their fixed digests: the approval stands with no world, the default world and the `owner` world, a changed question ends it with `merge_approval_keys.WORDS`, and the case with two seats and one answer is shown "by one expert"; and decision 7 in the merge facts that the worktree's own code makes (`merge_facts.facts_of`), with "by two experts". Tests first: the test of criterion 5 calls `merge_approval.stands` and the board's `reasons.reasons`, which exist, and on the base the board shows "by the experts" for the case with two seats and one answer.

No documentation task: `rg` for "one expert", "two experts" and "by the experts" over `docs/`, `README.md`, `landing/`, `skills/` and `agents/` finds no sentence that the change makes false.

## Decisions

- **The shown words are made at each reader from the record, and no key is added to the proposal.** A second list of words in `Proposed` would be a new key of a record, which takes two releases, and would leave the open proposals of today with the false count. It rests on `green_owner.decided` being a function of the decision alone.
- **The pull request's decision row keeps "by the experts: 2 answers of one model family (claude)".** It counts already, and names the family once.
- **The journal's entries take the shown words.** Nothing compares them with a digest.
- **The tests.** Criterion 5 reaches the compatibility rule, so it gets one test, which also checks the shown count and so fails on the base. Criterion 4 keeps today's behavior, which `test_each_decision_keeps_it_green_by_the_one_lab_setting_or_not` holds. The false count of criteria 1 to 3 is silent but reaches no topic, as I read them; the tester judges each by rule 2.
- **The suite is at its budget**, 1,181 of 1,181 test functions. A new function needs one removed that the rules of a test give no place, with its line under `## The bar`, or a row in a table that exists.

## What it will not verify

- The merge agent's reading of the new words in a real review: the installed Lem writes the merge brief of this pull request, with the old words. Task 2's proof shows the facts that the worktree's code makes; the first merge after an update shows a real one.
- Records of this Mac with no saved answers: criterion 1's decision 6 stands for them.
