"""One turn of a card's wait: the answer on record, else the owner's act on the page, else a
pick by time of the waiter (`app/asking/by_time.py`), which claims the page first."""

from functools import partial
from typing import TYPE_CHECKING

from lem.app.asking import by_time
from lem.cli.ask import answer, card_wait

if TYPE_CHECKING:
    from lem.app.asking.watch import Watch
    from lem.cli.ask.context import Context


def poll(here: Context, page: str, watch: Watch | None = None) -> answer.Words | None:
    """Read one turn of a wait, taking an end from either surface; with none, the owner's
    act first, then a pick by time when the card is due and the caller waits (`watch`; `lem ask
    close` takes none)."""
    kept = card_wait.recorded(here, page)
    if kept is None:
        ended = acted(here, page)
        if ended is not None:
            return ended
        claim = partial(here.overlay.claim, page)
        if watch is None or not by_time.took(watch, here.task, page, claim):
            return None
        kept = card_wait.recorded(here, page)
    if kept is not None and kept.get("from") in {"board", answer.LEM}:
        card_wait.after_board(here, page, kept)
    return kept


def acted(here: Context, page: str) -> answer.Words | None:
    """The owner's act on the page, ended as his: an answer, a chat or a dismiss. Lem's own
    claim of the page is no act of his: the waiter that made it writes the card's end."""
    told = here.overlay.outcome(page)
    if told.kind == "submitted" and told.payload != by_time.CLAIM:
        return card_wait.finished(
            here, page, "answered", answer.submitted(told.payload)
        )
    if told.kind == "dismissed":
        return card_wait.finished(here, page, "dismissed", {"status": "dismissed"})
    return None
