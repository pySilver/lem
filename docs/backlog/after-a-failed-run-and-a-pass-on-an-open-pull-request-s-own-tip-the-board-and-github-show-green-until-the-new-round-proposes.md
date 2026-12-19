---
worth: later
where: src/lem/model/owner/merging.py:proposed_wait
added: 2026-12-19
---
# After a failed run and a pass on an open pull request's own tip, the board and GitHub show green until the new round proposes

A pull request of a task is open and green. A run of the criteria's tests on its own tip fails, and a later run on the same tip passes. The board shows the task green with "waits for your merge", and GitHub's line stays green, until the new round proposes again; a merge the owner starts there is refused at once with the new round's reason.

The gate's pick A of plan talk question 2 of task small-landing-defects-from-the-suite-designs (94cb3225a) chose that the merge stops at once and what is shown changes at the new proposal. Task skipped-test-voids-review (decision 11) made changed test output say "not green" at once and left this case out, as a defect outside its change. The polish pass of skipped-test-voids-review saw it (2026-12-19); the base commit has it.
