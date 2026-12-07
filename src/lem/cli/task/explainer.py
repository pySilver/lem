"""`lem task explainer`: the explainer page of an approval, kept in the task.

    lem task explainer SLUG --kind KIND --page HTML --markdown MD

KIND is the approval the page is for: interview, criteria, question, breaker or plan. The task's
session or its lead runs it once the skill plannotator-visual-explainer made the page and its
Markdown version: Lem folds the Markdown into the page and writes it whole as
`explainer/KIND-N.html` (`app/tasks/explainers.py`), then says its name, its absolute path and
the board's addresses of it.
"""

from pathlib import Path

import click
import msgspec

from lem.app.tasks import explainers
from lem.cli import board_bases, place
from lem.model.task.explainers import KINDS, Kind
from lem.store import places


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task explainer`."""

    slug: str
    kind: Kind
    page: str
    markdown: str


def run(call: Call) -> explainers.Placed:
    """Place the page, and say where it is."""
    space = places.workspace(place.folder())
    draft = explainers.Draft(
        kind=call.kind,
        page=Path(call.page).resolve(),
        markdown=Path(call.markdown).resolve(),
    )
    return explainers.placed(space.state, call.slug, draft, board_bases.bases_of(space))


COMMAND = click.Command(
    "explainer",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--kind"],
            required=True,
            type=click.Choice(KINDS),
            help="the approval the page is for",
        ),
        click.Option(
            ["--page"],
            required=True,
            help="the HTML page the skill plannotator-visual-explainer made",
        ),
        click.Option(
            ["--markdown"],
            required=True,
            help="the page's Markdown version, for agents",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "The explainer page of an approval the owner gives: its Markdown version goes inside "
        "it, and Lem keeps it in the task as explainer/KIND-N.html."
    ),
)
