"""`lem ask put SLUG --file FILE` when the write that recorded the ask took it for the owner: the
task went alone, by his word on it or his "busy", after the command's first check and before
that write (`model/asks/placed.py`). The ask is on record already taken, and the command says
what it says in a task that goes alone (`put_alone.py`), with each question that had no
recommended option as one the session's own guess owes, which `lem task show` lists too
(`guesses_due`)."""

from typing import TYPE_CHECKING

from lem.app.asks.put_alone import Took, said
from lem.app.landing import text_now
from lem.model.asks import alone_picks, alone_put

if TYPE_CHECKING:
    from lem.model.asks.placed import Placed
    from lem.store.places import Workspace

GUESS = (
    "{0} Your own guess is owed for {1}: lem decisions log {2} --by lem --what QUESTION "
    '--chose GUESS --why "{3}: ask ASK, question N"'
)


def taken_of(ask: str, pick: alone_picks.Pick) -> alone_put.Taken | None:
    """One question Lem took for the owner in the ask `ask`, as the command gives it; None for
    one that waits for the session's guess."""
    if pick.chose is None or pick.decision is None:
        return None
    return alone_put.Taken(
        number=int(pick.question.removeprefix(f"{ask}/")),
        prompt=pick.prompt,
        chose=pick.chose,
        decision=pick.decision,
    )


def took(workspace: Workspace, slug: str, done: Placed) -> Took:
    """What the command says of the ask `done`, which its write took for the owner."""
    each = (taken_of(done.ask.id, one) for one in done.picks)
    picks = tuple(one for one in each if one is not None)
    owed = tuple(one.question for one in done.picks if one.decision is None)
    line = said(slug, picks)
    if owed:
        line = GUESS.format(line, ", ".join(owed), slug, alone_picks.WHY)
    return Took(
        picks=picks,
        say=line,
        text_waits=text_now.edited(workspace, slug),
        guesses_due=owed,
    )
