"""The last end of a move of Lem's own build of `main`, kept in Lem's home folder as
`main/moved` (the plan fresh-lem-after-each-merge, task 3, question 10 of its plan talk).

Each move writes it whole at its end, `lem use main`'s and a merge's alike: done, with the commit
the link `current` names now, or failed, with the commit it went for when its fetch had told it
and why, in git's or uv's own words. The next move that ends whole writes over a failure. It is a
file of Lem's home folder, not a task's record: the board's look shows a failure as the boards'
problem while the switch says `main`, and `lem version` prints it as `moved`. A file that is not
there, or that does not read, is no end: the next move writes it whole again.

    {"done": false, "commit": "<the full sha>", "why": "<git's or uv's words>",
     "at": "2026-12-11T17:10:00Z"}
"""

from pathlib import Path

import msgspec

from lem.hooks import switch
from lem.kernel import clock, files
from lem.kernel.errors import Refusal
from lem.records.base import Frozen, Moment

MOVED = "moved"


class Ended(Frozen, frozen=True, kw_only=True):
    """How the last move ended: whether it made `current` name a whole build; the commit
    `current` names after a move that is done, or the tip of `origin/main` a failed move went
    for (None when it failed before its fetch told it); why it failed; and when it ended."""

    done: bool
    commit: str | None = None
    why: str | None = None
    at: Moment


def path(home: Path | str) -> Path:
    """The file of the last end in Lem's home folder `home`."""
    return Path(switch.main_folder(str(home))) / MOVED


def written(home: Path, end: Ended) -> None:
    """Write `end` whole into Lem's home folder `home`."""
    files.write_whole(path(home), msgspec.json.encode(end))


def done(home: Path, commit: str) -> None:
    """Write that the move ended whole, with `current` at `commit`."""
    written(home, Ended(done=True, commit=commit, at=clock.now()))


def failed(home: Path, commit: str | None, error: Refusal | OSError) -> None:
    """Write that the move that went for `commit` failed with `error`."""
    why = error.why if isinstance(error, Refusal) else str(error)
    end = Ended(done=False, commit=commit, why=why, at=clock.now())
    written(home, end)


def read(home: Path | str) -> Ended | None:
    """The last end in Lem's home folder `home`; None when no move wrote one, or when the file
    does not read."""
    try:
        return msgspec.json.decode(path(home).read_bytes(), type=Ended)
    except OSError, msgspec.DecodeError:
        return None
