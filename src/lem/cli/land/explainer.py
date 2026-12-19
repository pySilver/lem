"""`lem land explainer`: the explainer page of a pull request.

    lem land explainer SLUG
    lem land explainer SLUG --tip TIP --round N --made --page HTML --markdown MD
    lem land explainer SLUG --tip TIP --round N --missing WHY

The task's session runs it when `lem land next` names the step `explainer`, before the proposal
(step 6 of `skills/lem/stages/land.md`), and again when the builder it names ends; `--made` of a
proposal's page takes the page's picture itself. On a pull request that Lem 0.4.26 opened, it
runs once the read that calls the owner is on record (step 7 of
`skills/lem/stages/land-owner.md`), with no `--round`, and takes no picture
(`app/landing/explainer_run.py`). `--picture` is no longer read: a line an older session copied
still runs.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import explainer_made, explainer_page, explainer_run
from lem.cli import place
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope

CODE = "explainer-end"
ONE_END = "--made --page HTML --markdown MD, or --missing WHY"


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land explainer`."""

    slug: str
    tip: str | None = None
    made: bool = False
    missing: str | None = None
    page: str | None = None
    markdown: str | None = None
    picture: str | None = None
    round: int | None = None

    def ended(self) -> explainer_page.Ended | None:
        """The builder's end the call writes down, or None when it asks what is owed; refused
        for an end with no tip, a tip with no end, both ends at once, and a page made with no
        drafts."""
        drafts = self.drafts()
        given = self.made or self.missing is not None
        if self.made and self.missing is not None:
            raise Refusal(
                CODE,
                "--made and --missing name two ends",
                f"give one: {ONE_END}",
            )
        if self.tip is None:
            if given:
                raise Refusal(
                    CODE,
                    "an end of the page needs the tip it is of",
                    f"add --tip TIP, the tip that lem land explainer {self.slug} named",
                )
            return None
        if not given:
            raise Refusal(CODE, f"--tip {self.tip} names no end", f"add {ONE_END}")
        return explainer_page.Ended(tip=self.tip, drafts=drafts, why=self.missing)

    def drafts(self) -> explainer_made.Drafts | None:
        """The builder's two drafts of a page made, or None for a page given up; refused for a
        page made that names no page or no Markdown version, and for drafts beside a page
        given up. A `--picture` is no draft: Lem takes the picture itself."""
        named = (self.page, self.markdown, self.picture) != (None, None, None)
        if not self.made:
            if named:
                raise Refusal(
                    CODE,
                    "--page, --markdown and --picture go only with --made",
                    f"give one: {ONE_END}",
                )
            return None
        if self.page is None or self.markdown is None:
            raise Refusal(
                CODE,
                "--made needs the page and its Markdown version",
                "add --page HTML --markdown MD, the builder's two drafts",
            )
        return explainer_made.Drafts(
            page=Path(self.page).resolve(), markdown=Path(self.markdown).resolve()
        )


def run(call: Call) -> Envelope:
    """Name the page owed, or write the builder's end."""
    return explainer_run.run(place.folder(), call.slug, call.ended(), call.round)


COMMAND = click.Command(
    "explainer",
    params=[
        click.Argument(["slug"]),
        click.Option(
            ["--tip"],
            help="the tip whose page the builder made or gave up, as the command named it",
        ),
        click.Option(["--made"], is_flag=True, help="the builder made the page"),
        click.Option(["--missing"], help="the builder gave the page up, and why"),
        click.Option(["--page"], help="with --made: the HTML page the builder made"),
        click.Option(
            ["--markdown"],
            help="with --made: the page's Markdown version, for agents",
        ),
        click.Option(
            ["--picture"],
            help=(
                "no longer read: Lem takes the picture of the page at --made; an older "
                "line that names it still runs"
            ),
        ),
        click.Option(
            ["--round"],
            type=int,
            help="the landing's round of the proposal, as the command named it",
        ),
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "The explainer page of a pull request: the builder that makes it, or why none is "
        "owed; with --tip, the builder's end."
    ),
)
