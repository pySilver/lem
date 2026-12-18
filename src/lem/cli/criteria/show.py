"""`lem criteria show`: a task's criteria, with their state.

    lem criteria show SLUG

The criteria of the task's plan, or the `criteria.md` of a fast-track task, checked against
their approval and the recorded changes: `small` says which, and `plan` names the file. A plan
opens with them:

    ## Acceptance criteria

    Size: full, because the export gets a new column and two readers of it.

    1. A CSV export holds the gift note of an order: order 1042 with the note "for Ania" has
       that text in its row.
       - test: `python3 -m unittest tests.test_export.GiftNote` in `tests/test_export.py`

`Size` is `full` (the standard track) or `small` (the fast track), with its reason. Under a
criterion come the steps of its case, its chart in a `mermaid` block, and then its tests or
`- no test: REASON`; a chart of several criteria goes under `## How it works`, after them.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.criteria import show
from lem.cli import place

if TYPE_CHECKING:
    from lem.model.criteria.standing import Shown


# The help of `lem criteria show`: the form of the criteria, which the interview and the plan
# write in (`criteria.parse`'s docstring on `main`, which `lem criteria --help` printed).
FORM = """A task's criteria, with their state.

The criteria open the plan, or `criteria.md` of a fast-track task, in this form:

\b
    ## Acceptance criteria

\b
    Size: full, because the export gets a new column and two readers of it.

\b
    1. A CSV export holds the gift note of an order: order 1042 with the note
       "for Ania" has that text in its row.
       - test: `python3 -m unittest tests.test_export.GiftNote` in `tests/test_export.py`
    2. An order with no gift note has an empty cell, not the word "None".
       - no test: the change is one paragraph of the README.

`Size` names the track, full (the standard track) or small (the fast track), with its reason
after `because`; a fast-track task has one criterion. A criterion is one business rule in plain
words with one concrete example. A criterion with more than one condition carries its case,
numbered steps under its sentence and before its tests; one with branches may carry its chart, a
`mermaid` block under it, and a chart of several criteria goes under `## How it works`, after
the section. A test names its command and its files, each in backticks. A criterion gets a test
only when its change could break silently something one of the project's topics (`flow.topics`)
names or a compatibility rule that the project's `AGENTS.md` names, or when it is the one journey
of a main path, and a new test only for a break that no test on the base catches: when
a test on the base fails on the criterion's code broken in a throwaway copy, the criterion says
`- no test: caught by NAME in `FILE`, run with `COMMAND``, and the review runs NAME on that break
again. Every other criterion says `- no test: REASON`. The criteria the
owner approves have no test lines: the lead adds them in the plan. The criteria of an interview
end with one `## The load`, after `## How it works` when there is one: how many, how fast it
grows and what must still hold at that size, or `No load: REASON`. `approve` refuses them
without it and keeps it in the owner's approval, where `show` reads it; a plan holds no load
part.
"""


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem criteria show`."""

    slug: str


def run(call: Call) -> Shown:
    """The task's criteria as they stand."""
    return show.shown(place.folder(), call.slug)


COMMAND = click.Command(
    "show",
    params=[
        click.Argument(["slug"]),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=FORM,
)
