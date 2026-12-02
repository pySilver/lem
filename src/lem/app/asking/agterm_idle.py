"""How long ago the owner gave his last input in agterm on this Mac, for a pick by time
(`model/owner/pick.py`): the least `idleMs` of agterm's open windows. `idleMs` is "milliseconds
since the last user input in the window, omitted before any activity", on `tree` only, one
window at a time (agterm's reference, read 2026-12-02), so the read is `agtermctl window list
--json`, then `agtermctl tree --json --window ID` for each open window, through the agtermctl
the owner named (`AGTERMCTL`) and the socket of the waiter's own session, all within one
deadline.

A sample counts only when at least one open window reports `idleMs`. None when agterm does not
answer in time, answers in a form Lem does not read, lists no open window, or no window reports
its input: unknown, which is not quiet. The waiter asks only when a card is due.
"""

import time
from datetime import timedelta
from subprocess import TimeoutExpired
from typing import TYPE_CHECKING

import msgspec

from lem.hooks import agterm_process

if TYPE_CHECKING:
    from collections.abc import Mapping

# The words of one call of agtermctl, and what it said.
type Words = tuple[str, ...]
type Said = dict[str, object]
# How long the whole scan may take, in seconds: a guess, long beside the milliseconds each call
# answers in.
SCAN = 10.0
# The span of a quiet that no message limits: the stamp's half of the check before the scan.
NEVER = timedelta.max


class Window(msgspec.Struct, frozen=True, kw_only=True):
    """One window of agterm, and whether it is open."""

    id: str
    open: bool = False


class Tree(msgspec.Struct, frozen=True, kw_only=True):
    """The one field of a window's tree that this read needs."""

    idle: int | None = msgspec.field(default=None, name="idleMs")


class Reply(msgspec.Struct, frozen=True, kw_only=True):
    """What `agtermctl --json` prints: whether it answered, and its result."""

    ok: bool = False
    answer: Said | None = msgspec.field(default=None, name="result")


# The windows that `window list` gives.
WINDOWS = tuple[Window, ...]


def idle(environ: Mapping[str, str]) -> timedelta | None:
    """The least time since his last input in an open window of agterm; None when unknown."""
    try:
        chosen = agterm_process.ask_environment(environ)
    except ValueError:
        return None
    try:
        return least(chosen, time.monotonic() + SCAN)
    except msgspec.ValidationError:
        return None


def least(environ: Mapping[str, str], deadline: float) -> timedelta | None:
    """The least time since his last input of the open windows that report it; None when
    agterm does not answer by `deadline` or no open window reports it."""
    listed = called(environ, ("window", "list", "--json"), deadline)
    if listed is None:
        return None
    spans = []
    for window in msgspec.convert(listed.get("windows"), WINDOWS):
        if not window.open:
            continue
        tree = called(environ, ("tree", "--json", "--window", window.id), deadline)
        if tree is None:
            return None
        found = msgspec.convert(tree.get("tree"), Tree).idle
        if found is not None:
            spans.append(timedelta(milliseconds=found))
    return min(spans, default=None)


def called(environ: Mapping[str, str], words: Words, deadline: float) -> Said | None:
    """The result of `agtermctl WORDS`, or None when agterm does not give one by
    `deadline`."""
    left = deadline - time.monotonic()
    if left <= 0:
        return None
    try:
        ran = agterm_process.run(environ, words, window=False, stdin=None, timeout=left)
    except OSError, TimeoutExpired:
        return None
    if ran.returncode:
        return None
    try:
        reply = msgspec.json.decode(ran.stdout, type=Reply)
    except msgspec.DecodeError, msgspec.ValidationError:
        return None
    return reply.answer if reply.ok else None
