"""The `Plannotator` port's adapter: Plannotator's own program, `plannotator`, in the main checkout,
with the command's environment (`docs/plans/2026-12-03-plannotator-port.md`).

The parts are in their modules: a page's open and its files (`plannotator_pages`,
`plannotator_page`), its run and its ready line (`plannotator_process`), its end
(`plannotator_ends`) and its stop (`plannotator_stop`), the Inbox (`plannotator_inbox`), the
Board's cards (`plannotator_cards`), and how a call runs and its output is read
(`plannotator_run`). This module adds the version and `bind`.
"""

import re
from typing import TYPE_CHECKING

from lem.adapters.plannotator_cards import CardCalls
from lem.adapters.plannotator_ends import PageEnds
from lem.adapters.plannotator_run import PROGRAM, last_words
from lem.ports.faults import Unanswered
from lem.ports.plannotator import Version

if TYPE_CHECKING:
    from lem.ports.place import Place

# What `plannotator --version` prints: `plannotator 0.29.17` (0.29.17, 2026-12-03).
VERSION = re.compile(r"plannotator (?P<number>[0-9]+(?:\.[0-9]+)+)")


class PlannotatorCli(PageEnds, CardCalls):
    """The whole port."""

    def version(self) -> Version:
        """The version `plannotator --version` prints."""
        ran = self.ran("--version")
        found = VERSION.fullmatch(ran.stdout.strip())
        if ran.returncode or found is None:
            raise Unanswered(
                PROGRAM, f"plannotator --version printed no version: {last_words(ran)}"
            )
        number = found["number"]
        return Version(
            text=number, parts=tuple(int(part) for part in number.split("."))
        )


def bind(place: Place) -> PlannotatorCli:
    """The adapter for `place`: `plannotator` in its main checkout, with the command's
    environment."""
    return PlannotatorCli(checkout=place.checkout, environ=place.environ)
