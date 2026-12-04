---
worth: later
where: src/lem/model/criteria/grill_lines.py:agent_line
added: 2026-12-04
---
# An agent that failed points the Inbox at a block that is not there

A grilling agent of the criteria fails, Astra (2). Lem's line for it is "Astra (2) failed; why is
in the block below." The pull request shows the agents' words in one fenced block below that line,
so the line is true there. The criteria's ask of `lem ask put --criteria`, which his Inbox and the
page at the Mac both show, draws the agents' words as a Markdown list under each agent's own line
(`src/lem/app/criteria/grilled_words.py:agent_words`), with the reason as the item "- Failed:
...", and no block.
