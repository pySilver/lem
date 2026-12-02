"""`lem criteria grilled`: what the grilling of the criteria found, as its readers show it.

    lem criteria grilled SLUG

The one reader of a grilling, which the owner's page and the lead take (`stages/interview.md`,
step 6; `prompts/lead.md`): `checks`, one line for each agent, with the line that one agent
grilled alone and the one that the criteria changed after the grilling; `obstacles`, one line
each, with the agents that named it; `view`, each agent's short view of how the work can be
built, as its guess; `merged`, the obstacles with their parts; and `grilling`, the record, with
each agent's own list whole. `holds` is true while an agent still reads within the bound.
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.criteria import grilled
from lem.cli import place

if TYPE_CHECKING:
    from lem.model.criteria.grill_lines import Told


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem criteria grilled`."""

    slug: str


def run(call: Call) -> Told:
    """What the task's grilling found."""
    return grilled.grilled(place.folder(), call.slug)


COMMAND = click.Command(
    "grilled",
    params=[
        click.Argument(["slug"]),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help="What the grilling of the criteria against the code found.",
)
