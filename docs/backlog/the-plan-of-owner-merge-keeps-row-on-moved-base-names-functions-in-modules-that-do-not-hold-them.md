---
worth: no
where: docs/plans/2026-12-03-owner-merge-keeps-row-on-moved-base.md
added: 2026-12-03
---
# The plan of owner-merge-keeps-row-on-moved-base names functions in modules that do not hold them

The plan `docs/plans/2026-12-03-owner-merge-keeps-row-on-moved-base.md`, in "How it works" and
"Tasks", names `mergeread.kept(landing, tree, *, owners)`, `mergeread.called(landing, *, careful)`
and `merging.calling`. The branch put them in `src/lem/model/landing/kept_read.py` (`kept`,
`called`, `counts`) and `src/lem/model/owner/merge_calls.py` (`calling`), since the gate's module
limits were full (decision 5 of the task). A reader who looks for `mergeread.kept` finds no such
function.
Decided against: the plan is frozen in the landing, and decision 5 of the task names the modules that took the functions
