"""`lem task explainer`: the explainer page of an approval, or of a page the owner asked one for,
kept in the task, and the Markdown version of a page of the task, read back for an agent.

    lem task explainer SLUG --kind KIND --page HTML --markdown MD
    lem task explainer SLUG --read NAME

KIND is the page it explains: interview, criteria, question, breaker or plan. The task's
session or its lead runs it once the skill plannotator-visual-explainer made the page and its
Markdown version: Lem folds the Markdown into the page and writes it whole as
`explainer/KIND-N.html` (`app/tasks/explainers.py`), then says its name, its absolute path and
the board's addresses of it.

With `--read`, an agent with a shell takes the Markdown version of an explainer page word for
word (the merge agent reads the fold in the page itself, `prompts/merge.md`): NAME is the page's
name inside the task's `explainer/` folder (`criteria-1.html`, `TIP/explainer.html`), and a page
that holds none is refused. `--read` takes none of the three words of a page to keep, and a page
to keep needs all three: either is a wrong call.
"""

from pathlib import Path

import click
import msgspec

from lem.app.tasks import explainers
from lem.cli import board_bases, place
from lem.cli.checks import listed
from lem.model.task.explainers import KINDS, Kind
from lem.store import places

# The words of a page to keep, which `--read` takes none of.
KEPT = ("kind", "page", "markdown")


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task explainer`: the three of a page to keep, or the one of a page to
    read."""

    slug: str
    kind: Kind | None = None
    page: str | None = None
    markdown: str | None = None
    read: str | None = None


def run(call: Call) -> explainers.Placed | explainers.Read:
    """Read the page `--read` names, or keep the page the three words give, and say where it
    is; refuse a call that mixes the two or keeps a page with fewer words."""
    if call.read is not None:
        if (call.kind, call.page, call.markdown) != (None, None, None):
            why = f"--read takes none of {listed(KEPT)}"
            raise click.UsageError(why, click.get_current_context())
        space = places.workspace(place.folder())
        return explainers.read(space.state, call.slug, call.read)
    draft = drafted(call)
    space = places.workspace(place.folder())
    return explainers.placed(space.state, call.slug, draft, board_bases.bases_of(space))


def drafted(call: Call) -> explainers.Draft:
    """The page to keep, refused unless the call gives each of its three words."""
    if call.kind is None or call.page is None or call.markdown is None:
        why = f"a page to keep needs each of {listed(KEPT)}"
        raise click.UsageError(why, click.get_current_context())
    return explainers.Draft(
        kind=call.kind,
        page=Path(call.page).resolve(),
        markdown=Path(call.markdown).resolve(),
    )


COMMAND = click.Command(
    "explainer",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--kind"],
            type=click.Choice(KINDS),
            help="the page it explains: interview, criteria, question, breaker or plan",
        ),
        click.Option(
            ["--page"],
            help="the HTML page the skill plannotator-visual-explainer made",
        ),
        click.Option(
            ["--markdown"],
            help="the page's Markdown version, for agents",
        ),
        click.Option(
            ["--read"],
            metavar="NAME",
            help=(
                "say the Markdown version of the task's page NAME, its name inside "
                "explainer/ (criteria-1.html, TIP/explainer.html), with no other option"
            ),
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "The explainer page of an approval, or of a page the owner asked one for: its Markdown "
        "version goes inside it, and Lem keeps it in the task as explainer/KIND-N.html. With "
        "--read, the Markdown version of a page of the task, for an agent."
    ),
)
