---
worth: later
where: src/lem/model/landing/phases.py:opened
added: 2026-12-03
---
# After GitHub refuses the owner's merge for a conflict, lem land next names the merge agent's merge

Task `gift-note` is `open` with tip `1111111`. The owner says to merge it, and the session runs
`lem land merge gift-note --by owner --tip 1111111`. GitHub refuses: "Pull Request has merge
conflicts", kept from `github`, of kind `base`, `by: owner`. The board shows the task under
"Waits for you" with GitHub's line. `lem land next gift-note` names the merge by the merge agent:
`reconcile.pending` names nothing for a refusal of kind `base`, and `moved_base.conflict_due`
takes only `by: merger`. `merge_asked.github_refusal` refuses that merge for the server and for
the merge agent on the same tip, so the step the session is told to take is refused each time,
until the owner acts on GitHub and gives his word again.
