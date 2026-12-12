"""The result of `lem land round`, read from the runner's record only
(`docs/plans/2026-12-12-lem-shows-a-progress-bar.md`, task 2).

revmux's exit 0 or 1 is a round that ran: revmux exits 1 when a round reports findings
(`review-tool.md`), and the findings are in `OUTPUT`. Any other exit of revmux, a record that says
`failed`, a revmux not found (127), and a runner gone with no end, are a failed round, whose why
names the exit, or the runner's words, and the last lines of `LOG` when revmux ran. Either way
the result names how the round ran, and the line the review copies into `review-N.md` when the
row showed no bar (`no_bar`) or the overlay stayed in sight (`shown`).
"""

from dataclasses import dataclass
from typing import TYPE_CHECKING, Literal

import msgspec

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.round_records import End, Round

# The exits of revmux that are a round that ran: none found, and findings.
RAN = frozenset((0, 1))
# The exit a shell gives for a program it did not find, which the review read as a failed round.
NOT_FOUND = 127
NO_BAR = "the row showed no bar: agterm did not open the round's overlay"
SHOWN = "the round's overlay stayed shown: agterm did not hide it"
GONE = "the round's runner ended before it wrote the round's end"
# How many of the last lines of `LOG` a failed round's why carries (a guess).
TAIL = 5

type Ran = Literal["overlay", "background"]


class Reported(msgspec.Struct, frozen=True, kw_only=True, omit_defaults=True):
    """What the command prints: how the round ran, revmux's exit, whether it failed, the lines
    for `review-N.md`, and the round's files."""

    ran: Ran | None = None
    revmux: int | None = msgspec.field(default=None, name="exit")
    failed: bool
    no_bar: str | None = None
    shown: str | None = None
    output: str
    log: str


@dataclass(frozen=True, kw_only=True, slots=True)
class Way:
    """How the round ran, and the lines on the bar and the overlay: `no_bar` and `shown` hold
    the words after the line's own."""

    ran: Ran | None = None
    no_bar: str | None = None
    shown: str | None = None


@dataclass(frozen=True, kw_only=True, slots=True)
class Ended:
    """The command's result, and the why of a failed round (None for a round that ran)."""

    reported: Reported
    why: str | None


def concluded(called: Round, end: End | None, way: Way) -> Ended:
    """The command's result for the runner's record `end`, None for no record."""
    revmux = None if end is None else end.revmux
    failed = revmux not in RAN
    reported = Reported(
        ran=way.ran,
        revmux=revmux,
        failed=failed,
        no_bar=None if way.no_bar is None else f"{NO_BAR}: {way.no_bar}",
        shown=None if way.shown is None else f"{SHOWN}: {way.shown}",
        output=str(called.output),
        log=str(called.log),
    )
    return Ended(reported=reported, why=failure(end, called.log) if failed else None)


def failure(end: End | None, log: Path) -> str:
    """Why the round failed: with the last lines of its log when revmux ran, or may have run;
    the runner's words alone when it did not, since `LOG` may then be an older round's."""
    if end is not None and end.failed is not None:
        return end.failed
    said = GONE if end is None else f"revmux exited {end.revmux}"
    return f"{said}; the last lines of {log}: {tail(log)}"


def tail(log: Path) -> str:
    """The last lines of `log`, joined; what is wrong when it does not read."""
    try:
        lines = log.read_text(errors="replace").splitlines()
    except OSError as error:
        return f"none ({error.strerror})"
    last = (line.strip() for line in lines[-TAIL:])
    return " | ".join(line for line in last if line) or "none"
