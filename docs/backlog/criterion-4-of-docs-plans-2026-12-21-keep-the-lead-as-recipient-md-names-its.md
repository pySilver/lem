---
worth: later
where: docs/plans/2026-12-21-keep-the-lead-as-recipient.md
added: 2026-12-21
---
# criterion 4 of docs/plans/2026-12-21-keep-the-lead-as-recipient.md names its limits by a helper's kind, but src/lem/app/sessions/reply_line.py gives the reply to any keyless helper's resume and to any keyless helper's first line after the lead's lost first line

Criterion 4 says that, but for the named limits, a reviewer, an expert, a worker or a probe whose line an older hook wrote never becomes the recipient, and names only a probe's keyless resume and a keyless reviewer startup after a lost first line; reply_line.before (line 88) takes any first line whose child is not true and restarted (line 114) takes any resume in the pane, so a run of reply_line.chosen at the tip, with launch None and True, gives probe-1 for a keyless probe startup after the lead's lost first line, expert-1 for a keyless Codex expert there and for a Codex expert's keyless resume of its own conversation, and bugs+impl found the same for a seat worker's and a reviewer's keyless resume; the plan's rule at line 84 gives the general form, lines 109 and 110 of What it will not verify and the docstring of test_here_shape.py's recipient table (lines 628 to 632, Never a probe, an expert, a reviewer or a worker) the narrow or wrong one; the base gives the same answers.

A must-fix of the change of task keep-the-lead-as-recipient, which review round 4 found (2026-12-21); the owner chose to merge the change with it open, filed as this item.
