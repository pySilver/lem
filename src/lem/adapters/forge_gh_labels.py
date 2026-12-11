"""The labels of a pull request through `gh`: each one made on the repository before a create or
an edit gives it, and read back in either shape GitHub gives them.

`gh pr create --label` fails on a label the repository does not have, so each label is made
first with `gh label create NAME --force`, which makes it or updates the one that is there in
place of a failure (`gh label create --help`, read 2026-12-07): no read of `gh label list`, whose
default limit is 30 labels, decides whether it is missing, and two tasks that propose at once
both pass. It sets the label's color and description again each time. `gh pr list --json labels`
gives a list of labels; the GraphQL read of one pull request (`forge_gh_queue.QUERY`) gives its
first 100, GitHub's most for one page, under `nodes`.
"""

from typing import TYPE_CHECKING

import msgspec

if TYPE_CHECKING:
    from lem.adapters.forge_gh_shell import Gh
    from lem.model.landing.autonomous import Label


class GhLabel(msgspec.Struct, frozen=True):
    """A label as GitHub names it."""

    name: str


class GhLabels(msgspec.Struct, frozen=True):
    """The labels of the GraphQL read: one page of them."""

    nodes: tuple[GhLabel | None, ...] | None = None


type Given = tuple[GhLabel, ...] | GhLabels | None


def names(given: Given) -> tuple[str, ...]:
    """The names of the labels as GitHub gave them, in either shape."""
    if given is None:
        return ()
    found = (given.nodes or ()) if isinstance(given, GhLabels) else given
    return tuple(label.name for label in found if label is not None)


def made(gh: Gh, labels: tuple[Label, ...]) -> None:
    """Make each label on the repository, or update the one that is there."""
    for label in labels:
        gh.said(
            "label",
            "create",
            label.name,
            "--force",
            "--color",
            label.color,
            "--description",
            label.description,
            "--repo",
            gh.named(),
        )


def flags(flag: str, labels: tuple[Label, ...]) -> tuple[str, ...]:
    """`flag NAME` for each label, as `gh pr create --label` or `gh pr edit --add-label` takes
    them."""
    return tuple(word for label in labels for word in (flag, label.name))
