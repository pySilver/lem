"""Where an open item that held a defect is now: `file` and `propose` read a key recorded before
with it (`docs/plans/2026-11-29-builder-told-of-other-tasks.md`, criterion 6).

A finding held by an item another open task's branch adds is recorded by that task and the
item's path, keyed `SLUG:PATH` (`model/landing/elsewhere.py`). Once that task lands, no open
branch adds the item, and after the base step the tip holds it by its path: the key reads as
that path, so the finding stays held and its `worth` is read from the tip. A file the own
branch adds at that path is the own branch's, never the landed item.
"""

from typing import TYPE_CHECKING

from lem.model.landing.elsewhere import parted
from lem.records.base import Frozen

if TYPE_CHECKING:
    from lem.model.landing.propose_facts import Facts


class Holders(Frozen, frozen=True, kw_only=True):
    """Where an open item can be now: the key of each item another open task's branch adds,
    the paths of the tip, and the paths the own branch adds against its merge base."""

    elsewhere: frozenset[str] = frozenset()
    tip: frozenset[str] = frozenset()
    own: frozenset[str] = frozenset()

    @classmethod
    def proposed(cls, facts: Facts) -> Holders:
        """Where an open item can be at a proposal: the items other open tasks' branches
        add, the tip's files `propose` asked about, and the items the own branch adds."""
        own = frozenset(filing.path for filing in facts.added)
        return cls(elsewhere=facts.elsewhere, tip=facts.in_tip, own=own)

    def now(self, key: str | None) -> str | None:
        """The key the item of `key` is held by now, None for no key. An item another task's
        branch adds that no open branch adds any more, but that the tip has at its path in a
        file the own branch does not add, came onto the base, where that task landed it: its
        path alone. Any other key stays as it is."""
        if key is None:
            return None
        task, path = parted(key)
        if task is None or key in self.elsewhere:
            return key
        landed = path in self.tip and path not in self.own
        return path if landed else key

    def holds(self, key: str | None) -> bool:
        """Whether an item holds `key` now: of the tip, or of another open task's branch."""
        found = self.now(key)
        return found in self.tip or found in self.elsewhere
