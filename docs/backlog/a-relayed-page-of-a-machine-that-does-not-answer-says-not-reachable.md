---
worth: no
where: src/lem/addons/peers/relay.py:unavailable
added: 2026-12-11
---
# A relayed page of a machine that does not answer says not reachable

A page relayed to a joined machine that does not answer gives a 502 with the plain text
"silvers-mac-mini is not reachable. The owner can see the boards that answer at /.", while the
workspaces page and the menu say "silvers-mac-mini does not answer · last answer 34h 00m ago" for
the same machine since task unreachable-board-card-queue-count (2026-12-10). The two say the same
fact in two wordings.

Decided against: both wordings say the machine is down and where to go, so the owner reads the same fact in each
