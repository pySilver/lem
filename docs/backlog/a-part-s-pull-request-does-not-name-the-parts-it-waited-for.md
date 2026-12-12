---
worth: no
where: src/lem/model/task/feature_parts.py:part_said
added: 2026-12-12
---
# A part's pull request does not name the parts it waited for

A feature `saved-items` splits into three parts: `save-endpoint ... (independent)`,
`ios-save-button ... (after save-endpoint)` and `android-saved-list ... (after save-endpoint)`.
When android-saved-list proposes its pull request into `feature/saved-items`, the line near its
top (`feature_parts.part_said`) says "Part 3 of 3 of the feature saved-items" and names the other
two parts with their status. It does not say that android-saved-list waited for save-endpoint
only, the part its heading's mark names, nor that it never waited for ios-save-button. A persona
of the task split-names-what-each-part-needs wished for that line on 2026-12-12.

Decided against: the feature's pull request lists the split with each part's mark, and a reviewer of one part reads its change, not its wait.
