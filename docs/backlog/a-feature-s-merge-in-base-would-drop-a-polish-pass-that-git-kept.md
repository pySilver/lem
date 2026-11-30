---
worth: no
where: src/lem/app/landing/base_polish.py:kept_each
added: 2026-11-30
---
# A feature's merge in base would drop a polish pass that git kept

On a feature's branch, `lem land base` takes in origin's base by a merge commit
(`base_merge.merged_in`), and `base.recorded` then calls `base_polish.polish` with the merge's tip.
The start is the tip `base` read, which is the merge's first parent and so an ancestor of the new
tip. `kept_each` takes the merge base of the start and the tip, which is the start itself, and
counts 0 commits from it to the start, against the feature's own commits from origin's base to the
tip, for example 3. The counts differ, so a polish pass on the record would be dropped though git
dropped nothing. No feature takes a polish pass today (`model/landing/feature.py`,
`polish_refusal`), so no landing meets it.

Seen by the builder of task polish-pass-survives-a-moved-base (2026-11-30); the base commit has it.

Decided against: no feature takes a polish pass, so only a reader of the code meets it
