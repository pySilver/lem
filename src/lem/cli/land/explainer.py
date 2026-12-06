"""`lem land explainer`: the explainer page of a merge that is the owner's.

    lem land explainer SLUG
    lem land explainer SLUG --tip TIP --made
    lem land explainer SLUG --tip TIP --missing WHY

The task's session runs it once the read that calls the owner is on record (step 7 of
`skills/lem/stages/land-owner.md`), and again when the builder it names ends
(`app/landing/explainer_page.py`).
"""

from typing import TYPE_CHECKING

import click
import msgspec

from lem.app.landing import explainer_page
from lem.cli import place
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.kernel.envelope import Envelope

ONE_END = "--made or --missing WHY"


class Call(msgspec.Struct, frozen=True, kw_only=True, forbid_unknown_fields=True):
    """The words of `lem land explainer`."""

    slug: str
    tip: str | None = None
    made: bool = False
    missing: str | None = None

    def ended(self) -> explainer_page.Ended | None:
        """The builder's end the call writes down, or None when it asks what is owed; refused
        for an end with no tip, a tip with no end, and both ends at once."""
        given = self.made or self.missing is not None
        if self.made and self.missing is not None:
            raise Refusal(
                "explainer-end",
                "--made and --missing name two ends",
                f"give one: {ONE_END}",
            )
        if self.tip is None:
            if given:
                raise Refusal(
                    "explainer-end",
                    "an end of the page needs the tip it is of",
                    f"add --tip TIP, the tip that lem land explainer {self.slug} named",
                )
            return None
        if not given:
            raise Refusal(
                "explainer-end", f"--tip {self.tip} names no end", f"add {ONE_END}"
            )
        return explainer_page.Ended(tip=self.tip, made=self.made, why=self.missing)


def run(call: Call) -> Envelope:
    """Name the page owed, or write the builder's end."""
    return explainer_page.run(place.folder(), call.slug, call.ended())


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
    ],
    callback=lambda **given: run(msgspec.convert(given, Call)),
    help=(
        "The explainer page of a merge that is the owner's: the builder that makes it, or "
        "why none is owed; with --tip, the builder's end."
    ),
)
