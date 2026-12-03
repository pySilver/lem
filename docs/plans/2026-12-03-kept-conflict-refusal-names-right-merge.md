# A kept GitHub conflict refusal starts a new round onto the base, not the merge agent's merge

careful: yes, because the change is in the rule that names the next step of an open pull request after a refused merge (`phases.pending`), which the topics "The landing lets through a change that should not land: ... one a person should merge" and "Lem changes a developer's repository without his word: a merge" reach; the read of the request named both.

## Acceptance criteria

Size: full, because the change reaches a careful topic: who merges an open pull request after GitHub refused a merge.

1. After GitHub refuses the merge agent's merge of the proposed tip for a conflict, the next step of the landing is a new round that brings the branch onto the base: nobody merges that tip, and the refusal asks the owner nothing.
   1. Task `gift-note` is `open`, with tip `1111111` and a read of the merge agent that says merge.
   2. Task `gift-wrap` merges into `main` and changes the same lines.
   3. The server's merge of `1111111` is refused by GitHub: "Pull Request has merge conflicts". The record keeps that refusal for `1111111`, from `github`, of kind `base`.
   4. `lem land next gift-note` names `start`: a new round onto the base, with GitHub's line in its why.
   5. The round brings the branch onto `main` (a builder resolves the conflict), runs the checks, and proposes tip `2222222`. The refusal of `1111111` no longer counts.
   6. Today step 4 names the merge by the merge agent, which GitHub's refusal on record stops each time.
2. Lem's own refusal of the merge agent's merge because the base moved still sends the task to a fresh read of the merge agent, and never to the owner's word.
   1. Task `gift-note` is `open`, with tip `1111111` and a read of the merge agent that says merge.
   2. Another task merges, and `main` moves.
   3. Lem refuses the server's merge of `1111111`: the base moved after the checks ran. The record keeps that refusal for `1111111`, from `lem`, of kind `base`.
   4. `lem land next gift-note` names `merge-review`: "no read of the merge agent covers this tip on origin's base as it is now", as on the base commit.

## How it works

```mermaid
flowchart TD
  A["The merge of the proposed tip is refused"] --> B{"Who refused it, and why?"}
  B -->|"GitHub, for a conflict"| C["A new round brings the branch onto the base"]
  B -->|"GitHub, for another reason"| D["The owner's word merges that tip"]
  B -->|"Lem, the base moved"| E["A fresh read of the merge agent"]
  C --> F["The new tip is proposed, and the old refusal no longer counts"]
```

## Tasks

1. **A kept GitHub conflict refusal of the proposed tip names a new round.** In `src/lem/model/landing/phases.py`, `pending` names `Due(step="start", why=...)` for a refusal kept for the proposed tip (`reconcile.refusal_for_tip`) whose source is `github`, whose kind is `base` (GitHub's word for a conflict, `adapters/forge_gh_pulls.denied`) and whose `by` is `merger` (the merge agent's merge, which the server runs; `app/landing/merge_reply.held` writes the caller's `by`), with GitHub's line in the why ("GitHub refused the merge of this tip: Pull Request has merge conflicts: a new round onto the base"), after the merge call on record and the hold of the task (`hold_refusal`) and before `resumes` and `round_due`. `reconcile.pending` keeps returning None for that refusal, so that `lem land start SLUG --conflicting` still starts while GitHub calls the pull request conflicting (`app/landing/start.called` reads `reconcile.pending`). `start.decide` (`src/lem/model/landing/start.py`) gives `Started.conflicting=True` for an open task's start while that refusal is kept for the proposed tip, with `--conflicting` or without it, and the round's start is not refused for the refusal on record. So the round is the same round the `conflict` wake starts, whichever entry starts it: the line of the move (`begin.line_of`: "the forge calls the pull request conflicting: the branch goes onto the base"), the journal's `LandAgain.conflicting` (`begin.begun`) and the pull request's line of a resolution (`app/landing/pr_sync.summary`) follow from that flag with no change of their own (question 5 of the talk). Check what a round does on a tip that already holds origin's base, where no rebase changes the tip and the same tip would be proposed again under the same refusal: the round must not come back for ever (see the decisions). The docstrings of `phases.pending` and `reconcile.pending` say the rule. Tests in `tests/unit/landing/test_behind.py`: `test_githubs_conflict_kept_for_the_tip_still_waits_for_the_owner` becomes the case of criterion 1, asserting the whole `Due` of `phases.due` (it fails on the base commit, where the step is the merge by the merge agent), the start that `start.decide` gives for it with no `--conflicting` (`conflicting=True`), and the line of its move that `begin.begun` writes; a case of criterion 2 for Lem's own refusal of kind `base` of the merge agent's merge on a moved base (`unit.landing.merges.moved`) asserts the whole `Due` that the base commit gives, `merge-review`; a GitHub refusal of kind `rule` still names the owner's merge; a GitHub refusal of kind `base` of the owner's merge (`by="owner"`, his own word or the server's carrying out of his approval that stands) gives the whole `Due` that the base commit gives. Run the unit level of `tests/unit/landing/` and `tests/unit/board/duties/`. Serves criteria 1 and 2. Files: `src/lem/model/landing/phases.py`, `src/lem/model/landing/reconcile.py`, `src/lem/model/landing/start.py`, `tests/unit/landing/test_behind.py`.
2. **The landing stage says what a GitHub conflict refusal takes.** `skills/lem/stages/land.md`, step 8, "The step's refusals": a bullet for GitHub's refusal for a conflict, beside the one for `behind`: the step keeps the refusal for the tip, nothing waits for the owner, and `lem land next SLUG` names a new round onto the base, which `stages/conflict.md` takes when GitHub calls the pull request conflicting; the bullet "GitHub refused the merge" names its other reasons only. Serves criterion 1. Files: `skills/lem/stages/land.md`.

## Decisions of the plan

- **The new round, by the owner's note "Change 1 to a new round"** on the criteria page (2026-12-03). It is the path the server already takes while GitHub calls the pull request conflicting: the `conflict` wake, and no `refused` wake (`board/duties/conflict.tick`), and the server runs no merge then (`board/duties/merge.py`).
- **Only the merge agent's merge** (`Refused.by == "merger"`), as criterion 1 says. GitHub's refusal of the owner's merge for a conflict (`by="owner"`: his own word, which `merge_asked.github_refusal` lets him give again, or the server's carrying out of his approval that stands, which `merge_approval_keys.held` treats as a block of that approval) keeps the step it takes today: the change does not reach his word or the rulings on his approval (question 4 of the talk).
- **The rule goes in `phases.pending`, not `reconcile.pending`.** `app/landing/start.called` lets `lem land start SLUG --conflicting` start only while `reconcile.pending` names nothing, so a step named there would stop the conflict round.
- **A tip that already holds origin's base** cannot conflict with it, so GitHub's word is older than the base Lem sees. The builder reads what a round does there; when it proposes the same tip again under the same refusal, the step for that tip is the owner's word, as for any other refusal of GitHub, so that no round comes back for ever.
- **A new proposal clears the refusal**, which is kept for the old tip only (`reconcile.refusal_for_tip`, `merge_asked.github_refusal`): no change of the record is needed.

## What it will not verify

- A real refusal by GitHub for a conflict: the unit cases write the refusal the adapter makes from GitHub's words (`denied` gives kind `base` for "conflict"), and no test reaches GitHub.
