"""The page's card metadata."""

from typing import Literal

from lem.records.base import Frozen

type Mode = Literal["single", "multi", "text", "tune"]
type End = Literal["answered", "dismissed", "closed"]


class Option(Frozen, frozen=True, kw_only=True):
    """An option as the card showed it, with its gray line and whether it is the one the
    session recommends (`subtitle` and `recommended`, keys that Lem 0.4.5 reads past)."""

    id: str
    label: str
    subtitle: str | None = None
    recommended: bool = False


class Prompt(Frozen, frozen=True, kw_only=True):
    """One question on the page, with its options and mode, and the page's words around it
    in Markdown (`context`, a key that Lem 0.4.5 reads past)."""

    id: str
    prompt: str
    mode: Mode
    options: tuple[Option, ...]
    optional: bool = False
    minimum: int = 0
    maximum: int | None = None
    context: str | None = None


class Card(Frozen, frozen=True, kw_only=True):
    """The session that shows the card and what it asks."""

    page: str
    session: str
    prompts: tuple[Prompt, ...]
