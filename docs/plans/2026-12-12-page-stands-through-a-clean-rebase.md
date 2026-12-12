# The pull request's page stands through a clean rebase

careful: yes, because the page and its picture are what the owner reads before he merges ("A decision that is the owner's is taken without him, or one taken for him is missing from the pull request he reads"), and a wrong "same" would show him the page of a change that is not the one the pull request merges.

## Acceptance criteria

Size: full, because the rule touches the landing's explainer step, the pull request's text and the record of a page, and each reader of the page finds it by its tip.

1. When replaying `aaa111` onto the new `main` gives no conflict and the same content in every file as `bbb222`, and the checks pass on `bbb222`, Lem moves pull request 340 to `bbb222` with its old page and the same picture, makes no new page or picture, and keeps one picture comment that says the picture was made for `aaa111` and holds for `bbb222`; the board and the merge question also show that page as the page of `bbb222`.
   1. Pull request 340 is open at commit `aaa111`, with its page and the picture of that page in one comment.
   2. Another task lands, and `main` moves.
   3. Lem rebases the branch of pull request 340 onto the new `main`; its newest commit is now `bbb222`.
   4. Lem checks the rebase: replaying `aaa111` onto the new `main` gives no conflict and the same content in every file as `bbb222`.
   5. The checks run on `bbb222` and pass.
   6. Lem moves pull request 340 to `bbb222`: no agent makes a page, and no new picture is taken.
   7. The pull request has one picture comment, with the same picture and a text that says it was made for `aaa111` and holds for `bbb222`.
2. Near the top of the pull request text, one line says the page was made for `aaa111` and still holds for `bbb222`, because moving the change onto the new `main` had no conflict and left every file the same as replaying `aaa111` gives, and the pull request's list of check results names `bbb222` and each check that passed on it.
3. When the rebase had a conflict, or its files are not exactly those of before, an agent makes a new page and picture for the new commit, and Lem does not update the pull request until they exist, then replaces the old picture comment with the new one, as today.
   1. Pull request 341 is open at commit `ccc333`, with its page.
   2. `main` moves, and the rebase onto it has a conflict that an agent fixes; the newest commit is now `ddd444`.
   3. Replaying `ccc333` onto the new `main` has a conflict, or its files are not exactly the files of `ddd444`.
   4. An agent makes a new page and picture for `ddd444`; then Lem moves pull request 341 to `ddd444`, and its one picture comment is now the picture of `ddd444`.
4. A clean rebase that leaves every file the same still gets a new page when something on the old page would now read differently (the verdict, a reason it is not green, the checks line, a criterion's proof, a decision, or a result of Lem's review that came after the page), or when Lem kept no copy of what the old page tells (Lem 0.4.31 keeps one; an older release may not), and the pull request text says in one line which of these made the new page.
   1. Pull request 342 is open at `eee555`; its page says "Checks: 6 commands passed".
   2. Another task lands and adds a seventh check command to the base's settings.
   3. The rebase is clean and gives `fff666` with the same files; 7 commands pass on it.
   4. Lem makes a new page and picture for `fff666`, which say 7 commands, and the text of pull request 342 says that the page is new because the checks line changed.
5. A page carries over to a new commit the same way whether Lem 0.4.31 or this release made it: after an update from 0.4.31, the page 0.4.31 made for `aaa111` holds for `bbb222`, and after going back to 0.4.31 with pull request 340 open at `bbb222`, 0.4.31 shows the page of `aaa111` as the page of pull request 340, with no new page and no error.

## How it works

The step `explainer` decides, before it names a builder, whether the page of the tip proposed before stands for the tip now.

```mermaid
flowchart TD
  A["The landing needs a page for the newest commit"] --> B{"Was another commit proposed, with its page and picture made?"}
  B -->|"no"| N["An agent makes a new page and picture"]
  B -->|"yes"| C{"Does git merge that commit onto the base now with no conflict, into exactly the files of the newest commit?"}
  C -->|"no"| N
  C -->|"yes"| D{"Did a review answer after the page, or do the lines the page tells differ now?"}
  D -->|"yes"| R["An agent makes a new page and picture, and the pull request says why"]
  D -->|"no"| S["The page and picture stand: Lem copies the page under the newest commit, with no agent"]
  S --> P["The pull request names the newest commit, its checks, and the commit the page was made for"]
```

## Tasks

1. **The rule of a page that stands** (criteria 1, 3, 4; tests first: the rule takes facts and returns a result, and a red unit case tells the builder what to make). A pure function in `src/lem/model/landing/` (a new module beside `explainer_row.py`) that takes the tip proposed before (`Landing.proposed`), its page record (`records/landing/explainer.Page`) and whether its picture reads, git's answer for the merge of that tip onto origin's base now against the tree of the tip now (the test of `app/landing/propose_onto.approved`, asked for the tip proposed before and not only an approved one), whether a review of the change answered after that page was made (`Landing.reviews`, by its moment against `Page.at`), and the lines Lem gives a page builder now (`explainer_given.text_of` for the record now) beside the lines the old page was made from (None when Lem kept none): the copy that `lem land explainer --made` keeps beside the page it writes, `explainer/OLDTIP/lines.md`, a copy of the drafts' lines file as the builder had it (task 2); for a page of Lem 0.4.31, which keeps no such copy, the drafts' lines file of the old tip (`explainer_given.path_of`) only when its modification time is not after the old page's `Page.at`, since `explainer_round.owed_envelope` writes that file again whenever a later round on the same tip owes a page, and a round that stopped before its `--made` leaves lines that no page holds (question 2 of the plan talk); the notes the old page was made from, `explainer/OLDTIP/notes.md`, beside `notes.md` of the task's folder now, each as a person reads it (`page_seen.flat`), since the page tells each line of the notes' `## Decisions` (the lead's careful call with its why among them) and what the notes leave open, which no line of `explainer_given.text_of` holds (question 4); and gives the tip whose page stands, or the cause why none stands: no page proposed before, a conflict or another tree, a review after the page, other lines, other notes, or no lines of the old page. A page of Lem 0.4.31 keeps no notes, and its notes are not compared (criterion 5). It never reads git or files itself.
2. **The step `explainer` takes the page that stands** (criteria 1, 3, 4, 5; tests after: where the facts are gathered decides where the cases go). In `src/lem/app/landing/explainer_round.py` (and the module that gathers its facts), before a builder is named: gather the facts of task 1, and when a page stands, copy the page and the picture of the old tip into `explainer/NEWTIP/`, write `explainer/NEWTIP/lines.md` as the lines now and `explainer/NEWTIP/notes.md` as the notes now, and write its `explainer.json` as a made page of the new tip in the landing's round, with new keys beside the old ones that name the tip and the round it was made in (`records/landing/explainer.Page`, the two-release rule: no old key renamed or removed, a record of Lem 0.4.31 still reads, and Lem 0.4.31 reads the new record as a made page of the new tip). Then no builder is owed, and every reader that finds a page by its tip (`merge_brief.py`, `merge_questions.py`, `addons/inbox/`, the board, `propose_picture.py`) finds it with no change. The step names no builder and says in its `say` that the page stands and for which tip it was made. When none stands for a cause other than "no page proposed before" and "a conflict or another tree", the cause is kept where the pull request's text reads it (criterion 4), as a new key of the new page's record that its builder's `--made` end keeps. `--made` (`explainer_end.ended`, `explainer_made.made`) also writes `explainer/TIP/lines.md`, a copy of the drafts' lines file it was given, and `explainer/TIP/notes.md`, a copy of `notes.md` of the task's folder (question 4), beside the page and before the end that says made, so the lines a page was made from stay when a later round on the same tip writes the drafts' file again (question 2 of the plan talk). Lem 0.4.31 reads no such file, and its folder takes it with no change.
3. **The pull request says it** (criteria 2 and 4; tests after: the text's shape decides its case). In the body of `src/lem/app/landing/pr_text.py` and its blocks (`pr_explainers.py`, `pr_results.py`): near the top, one line when the merge page of the proposed tip stands (made for `OLD`, holds for `NEW`, the rebase had no conflict and changed no file of the change), or one line with the cause when a new page came after a clean rebase; and the results name the proposed tip with its checks. In `propose_picture.py`, the comment of a page that stands is edited in place: its marker becomes the one of the new tip and round, its text says the picture was made for `OLD` and holds for `NEW`, and the part of its body that holds the uploaded picture stays as it is, so the pull request keeps its one picture comment, no picture is taken, and no new comment notifies a reader. The forge port gains the edit of a comment's body (`ports/`, `adapters/forge_gh_comments.py`, through `gh api --method PATCH repos/OWNER/NAME/issues/comments/ID`), beside its post and its delete; when no comment of Lem holds the old marker (a hand deleted it), the same picture is posted as a new comment with that text.
4. **The documents** (writer). `skills/lem/stages/land.md`, the step of the explainer page, and `docs/pull-request.md` and `docs/merge.md` where they say that each proposal gets a new page: a page stands through a clean rebase, by the rule of task 1, and the pull request says when it stands and why a new one came. The docstrings of `model/landing/explainer_row.py` and `app/landing/propose_picture.py` are the builders'.

## Decisions of the plan

- **A copy, not a pointer.** The page that stands is copied under the new tip with a record that names the tip and the round it was made in, so that each of the six readers that find a page by its tip reads it with no change. It rests on the readers listed by `grep -rn "page_path\|page_of\|pr_explainers.made" src/lem` at 67f682a56. A pointer read by each reader would change six readers and leave one missed.
- **The tip proposed before, not only the one he approved.** `propose_onto.approved` asks git only for the tip the owner approved; this task asks the same test for the tip proposed before, whoever acts, since the page is read by the merge agent too.
- **What the page tells is compared word for word, with the lines the page was made from.** The lines Lem gives a page builder (`explainer_given.text_of`: the verdict, the checks line, each criterion with its proof, each decision, the reasons) hold no commit and no time, and `lem land explainer --made` already holds a made page to them (`explainer_held.py`); a page stands only when they are the same now, and when no review answered after the page, which is a builder input outside those lines (`explainer_inputs.owed`). Decision 3 of the task's record (the lead's pick, unsettled: the experts split on the listed options and agreed in substance).
- **The pull request says why a new page came** after a clean rebase. Decision 2 of the task's record (the dialectic).
- **The picture comment is edited in place** when the page stands, with a text that says it holds for the new tip: the teammate persona asked in its second read that the comment say it holds for the new commit, and in its fourth read that no deleted and posted comment fill a reviewer's notifications. The edit is one more method of the forge port; the failure it prevents is a delete and a post on every clean rebase, which notify each watcher of the pull request and take away the comment a reviewer may have answered under, and without it a reader gets one more notification for each clean rebase.

## What it will not verify

- The real time saved: Astra's 746 turns and 25 pictures are an unmeasured estimate, and this task measures none.
- A page that a hand edited after it was made: the copy takes the files as they are.
- The notes of a page that Lem 0.4.31 made: it kept no copy of them, so a page of 0.4.31 stands on its lines alone (criterion 5), and a change of the notes alone between its tip and the new one is not seen (question 4 of the plan talk).
