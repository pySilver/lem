"""An open question stays while the session works on the owner's answer, and a card that asks
his yes to the criteria stays while the criteria's row stands for it (`open_cards.folded`): a
turn of the session withdraws and sends again neither of the two."""

from typing import TYPE_CHECKING

import msgspec

from lem.model.owner import held, open_cards

if TYPE_CHECKING:
    from lem.app.owner.looking import Looked
    from lem.model.owner.looks import Look, Rows


def keys(seen: Looked) -> frozenset[str]:
    """Use the same row keys as the board, including a breaker's number."""
    rows = (restored(look) for look in seen.looks)
    found = frozenset(row.key for group in rows for row in group)
    return found.union(*(open_cards.folded(look) for look in seen.looks))


def restored(look: Look) -> Rows:
    """Read the held row as it will be when the live session ends its turn."""
    session = look.session
    if session is None or not session.live or not session.working:
        return ()
    quiet = msgspec.structs.replace(session, working=False)
    ready = msgspec.structs.replace(look, session=quiet)
    return held.hold_rows(ready)
