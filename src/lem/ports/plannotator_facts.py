"""A facts page of `plannotator setup-goal facts BUNDLE --json`: the facts Lem writes, and the one
line the page prints at its end, `submitted` with each fact as the owner left it, or `dismissed`
(Plannotator's `packages/core/goal-setup.ts`, `createFactsResult`). The bundle's `title` is the
page's heading, as in `plannotator_interview`.
"""

from lem.ports.plannotator_interview import Title
from lem.ports.plannotator_pages import Dismissed
from lem.records.base import Frozen


class Fact(Frozen, frozen=True, kw_only=True):
    """One fact as Lem gives it to the owner: its id, its text, and whether it is accepted."""

    id: str
    text: str
    accepted: bool = False
    comment: str | None = None


class Facts(Frozen, frozen=True, kw_only=True):
    """The bundle of a facts page: its title and its facts."""

    title: Title
    facts: tuple[Fact, ...]


class FactAnswer(Frozen, frozen=True, kw_only=True):
    """One fact as the owner left it: its text, the new one when he edited it, whether he
    accepted it or removed it, and his comment."""

    id: str
    text: str
    accepted: bool
    removed: bool
    comment: str | None = None


class FactsResult(Frozen, frozen=True, kw_only=True):
    """Every fact of the bundle, in its order."""

    facts: tuple[FactAnswer, ...]


class FactsGiven(
    Frozen,
    frozen=True,
    kw_only=True,
    tag_field="decision",
    tag="submitted",
    rename={"checked": "result"},
):
    """The owner submitted the facts: each as he left it, Plannotator's `result`."""

    checked: FactsResult


type FactsEnd = FactsGiven | Dismissed
