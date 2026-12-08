"""`lem task explainer`: the explainer page of an approval, kept in the task, and the Markdown
version of a page of the task, read back for an agent.

    lem task explainer SLUG --kind KIND --page HTML --markdown MD
    lem task explainer SLUG --read NAME

KIND is the approval the page is for: interview, criteria, question, breaker or plan. The task's
session or its lead runs it once the skill plannotator-visual-explainer made the page and its
Markdown version: Lem folds the Markdown into the page and writes it whole as
`explainer/KIND-N.html` (`app/tasks/explainers.py`), then says its name, its absolute path and
the board's addresses of it.

With `--read`, an agent that reads an explainer page (the merge agent) takes its Markdown version
word for word: NAME is the page's name inside the task's `explainer/` folder (`criteria-1.html`,
`TIP/explainer.html`), and a page that holds none is refused. `--read` takes none of the three
words of a page to keep, and a page to keep needs all three: either is a wrong call.
"""

from pathlib import Path

import click
import msgspec

from lem.app.tasks import explainers
from lem.cli import board_bases, place
from lem.cli.checks import Given, counted, listed
from lem.model.task.explainers import KINDS, Kind
from lem.store import places

# The words of a page to keep, which `--read` takes none of, and the word of a page to read.
KEPT = ("kind", "page", "markdown")
READ = "read"
SLUG = "slug"


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task explainer` that keep a page."""

    slug: str
    kind: Kind
    page: str
    markdown: str


class ReadCall(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem task explainer --read`."""

    slug: str
    read: str


def run(call: Call) -> explainers.Placed:
    """Place the page, and say where it is."""
    space = places.workspace(place.folder())
    draft = explainers.Draft(
        kind=call.kind,
        page=Path(call.page).resolve(),
        markdown=Path(call.markdown).resolve(),
    )
    return explainers.placed(space.state, call.slug, draft, board_bases.bases_of(space))


def run_read(call: ReadCall) -> explainers.Read:
    """Say the Markdown version of the page."""
    space = places.workspace(place.folder())
    return explainers.read(space.state, call.slug, call.read)


def called(given: Given) -> explainers.Placed | explainers.Read:
    """Read the page `--read` names, or keep the page the three words give; refuse a call that
    mixes the two or keeps a page with fewer words."""
    if given.get(READ) is not None:
        if counted(given, KEPT):
            why = f"--read takes none of {listed(KEPT)}"
            raise click.UsageError(why, click.get_current_context())
        asked = {SLUG: given[SLUG], READ: given[READ]}
        return run_read(msgspec.convert(asked, ReadCall))
    if counted(given, KEPT) != len(KEPT):
        why = f"a page to keep needs each of {listed(KEPT)}"
        raise click.UsageError(why, click.get_current_context())
    kept = {word: given[word] for word in (SLUG, *KEPT)}
    return run(msgspec.convert(kept, Call))


COMMAND = click.Command(
    "explainer",
    params=[
        click.Argument([SLUG]),
        click.Option(
            ["--kind"],
            type=click.Choice(KINDS),
            help="the approval the page is for",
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
    callback=lambda **given: called(given),
    help=(
        "The explainer page of an approval the owner gives: its Markdown version goes inside "
        "it, and Lem keeps it in the task as explainer/KIND-N.html. With --read, the Markdown "
        "version of a page of the task, for an agent."
    ),
)
