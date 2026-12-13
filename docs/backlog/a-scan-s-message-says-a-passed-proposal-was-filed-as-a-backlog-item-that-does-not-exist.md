---
worth: later
where: src/lem/addons/scan/told.py:section_of
added: 2026-12-13
---
# A scan's message says a passed proposal was filed as a Backlog item that does not exist

The scan of 2026-12-16 files the proposal "scan of 2026-12-16 #1" in the repository lem, with the
area `board`. The retro's judge passes it with `lem proposals verdict`, harm 3. A pass writes no
item, so the day record gets a `passed` entry with the path
`.lem/state/backlog/proposal-scan-2026-12-16-1.md`, no file is at that path, and
`review/findings.json` holds the finding as `open`.

Then `lem scan tell` writes the scan's told file and sends it to the owner's Inbox. The file's head
(`addons/scan/told.py`, `INTRO`) says each proposal comes "with the reviewer's verdict and the
Backlog item it became". Its section (`section_of`, through `told_text.verdict_of` with no
findings, so `filed_of`) says "Verdict: filed on 2026-12-16 as an item of `board`." and "Item:
`.lem/state/backlog/proposal-scan-2026-12-16-1.md`." The run's verdict line
(`addons/scan/verdicts.py`, `verdict_of`) reads "item
.lem/state/backlog/proposal-scan-2026-12-16-1.md, which is done", because `there` is false for a
pass with no item.

The owner reads that the proposal became a Backlog item and that the item is done. The board's
Backlog has no such item, and no review asks the finding: the repository's review asks only the
kinds night and retro (`review_choice.chosen`). The text is wrong for each scan pass from the
release that carries repository-review-one-message until the scan's own review
(`docs/plans/2026-12-13-periodic-review-one-message.md`, its third part) replaces the scan's
message.
