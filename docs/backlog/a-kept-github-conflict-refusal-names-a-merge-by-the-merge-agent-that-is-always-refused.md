---
worth: no
where: src/lem/model/landing/reconcile.py:pending
added: 2026-11-30
---
# A kept GitHub conflict refusal names a merge by the merge agent that is always refused

The merge agent's merge of tip T is refused by GitHub for a conflict, and the record keeps a
`Refused` with source `github` and kind `base` for T. `reconcile.pending` returns None for every
refusal of kind `base`, so `phases.opened` goes on to the merge by the merge agent. That merge is
always refused (`merge_asked.github_refusal`), so `lem land next SLUG` names a step that cannot
succeed, where the real next step is the owner's word.
Decided against: the merge it names merges nothing, and its refusal sends the task to the owner's word
