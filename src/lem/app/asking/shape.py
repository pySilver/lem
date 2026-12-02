"""The page's card metadata."""

from typing import Literal

from lem.records.base import Frozen

type Mode = Literal["single", "multi", "text", "tune"]
type End = Literal["answered", "dismissed", "closed"]


class Option(Frozen, frozen=True, kw_only=True):
    """An option as the card showed it, with its gray line, whether it is the one the session
    recommends, and why (`subtitle` and `recommended`, keys that Lem 0.4.6 reads past, and
    `why`, one that Lem 0.4.7 reads past).

    Past the owner's yes the gray line is the end of the option's story, and exactly one
    option is recommended, with its reason (`app/asking/picture.py`)."""

    id: str
    label: str
    subtitle: str | None = None
    recommended: bool = False
    why: str | None = None


class Prompt(Frozen, frozen=True, kw_only=True):
    """One question on the page, with its options and mode, the page's words around it in
    Markdown (`context`, a key that Lem 0.4.6 reads past), and, keys that Lem 0.4.7 reads
    past, the parts of its picture after the owner's yes: what was agreed (`agreed`, one line),
    the case (`case`, one line for each step), its `mermaid` source (`chart`), and what waits
    for its answer: why the task cannot go on at all (`stopped`), the work that waits while the
    rest goes on (`holds`), and what the choice affects (`stakes`); and exactly one of how a
    later "no" of his undoes the step that follows the recommended option (`undo`) and what
    that step destroys while the build runs (`irreversible`), keys that Lem 0.4.7 reads past:
    only a card with `undo` may be taken by time."""

    id: str
    prompt: str
    mode: Mode
    options: tuple[Option, ...]
    optional: bool = False
    minimum: int = 0
    maximum: int | None = None
    context: str | None = None
    agreed: str | None = None
    case: tuple[str, ...] = ()
    chart: str | None = None
    stopped: str | None = None
    holds: tuple[str, ...] = ()
    stakes: str | None = None
    undo: str | None = None
    irreversible: str | None = None


class Card(Frozen, frozen=True, kw_only=True):
    """The session that shows the card and what it asks."""

    page: str
    session: str
    prompts: tuple[Prompt, ...]
