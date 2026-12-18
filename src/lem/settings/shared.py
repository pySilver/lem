"""The tables more than one file may hold, `[seats]`, `[naps]` and `[state]`, and the
developer's `[ask]` (docs/settings.md).

A seat is one string, `agent/model:effort` (the owner, 2026-11-17); `seats.py` reads its parts
and holds which seat must be written whole. Lem's own seat for each is "claude/opus:high" (the
owner, 2026-11-22 and 2026-11-23), and its experts are the newest Fable through Claude Code and
the newest Astra through Codex (2026-11-18). The brainstorm sits on Fable, with the fallback,
Opus, in its place when Fable cannot start (the owner, 2026-12-08: "we talk to Fable with Opus
fallback for brainstorm session"), at `high`, the effort of Lem's other Fable seat. The days
the state folder keeps are the owner's thirty (2026-11-21).
"""

from typing import Annotated, Literal

import msgspec

from lem.settings.table import Table, Words

SEAT = "claude/opus:high"
EXPERTS = ("claude/fable:high", "codex/gpt-6.3-astra:high")
BRAINSTORM = "claude/fable:high"
KEEP_DAYS = 30

type Days = Annotated[int, msgspec.Meta(ge=1)]
type Experts = Annotated[tuple[Words, ...], msgspec.Meta(min_length=1, max_length=2)]
type Fallback = Words | Literal[False]
type Style = Literal["refined", "minimal", "bold", "terminal"]
type Review = Literal["auto", "always", "never"] | bool
type Statuses = dict[Literal["asking", "answered"], tuple[Words, ...]]


class Seats(Table, frozen=True, kw_only=True):
    """`[seats]`: who sits where, each "agent/model:effort"."""

    reviewer: Annotated[
        Words,
        msgspec.Meta(
            description='seats.reviewer: a whole seat, as "codex/gpt-6.3-astra:high"'
        ),
    ] = SEAT
    planner: Annotated[
        Words,
        msgspec.Meta(description='seats.planner: a whole seat, as "claude/opus:high"'),
    ] = SEAT
    builder: Annotated[
        Words, msgspec.Meta(description='seats.builder: a seat, as "codex/model:high"')
    ] = SEAT
    tester: Annotated[
        Words, msgspec.Meta(description='seats.tester: a seat, as "codex/model:high"')
    ] = SEAT
    writer: Annotated[
        Words, msgspec.Meta(description='seats.writer: a seat, as "claude/model:high"')
    ] = SEAT
    merger: Annotated[
        Words, msgspec.Meta(description='seats.merger: a seat, as "claude:high"')
    ] = SEAT
    session: Annotated[
        Words, msgspec.Meta(description='seats.session: a seat, as "claude:high"')
    ] = SEAT
    experts: Annotated[
        Experts,
        msgspec.Meta(
            description='seats.experts: one or two whole seats, as ["claude/fable:high"]'
        ),
    ] = EXPERTS
    fallback: Annotated[
        Fallback,
        msgspec.Meta(
            description='seats.fallback: a whole seat, as "claude/opus:high", or false'
        ),
    ] = SEAT
    brainstorm: Annotated[
        Words,
        msgspec.Meta(
            description=(
                'seats.brainstorm: a whole seat of claude or codex, as "claude/fable:high"'
            )
        ),
    ] = BRAINSTORM


class Naps(Table, frozen=True, kw_only=True):
    """`[naps]`: whether Lem takes a nap now and then."""

    on: Annotated[bool, msgspec.Meta(description="naps.on: true or false")] = False


class State(Table, frozen=True, kw_only=True):
    """`[state]`: the days the state folder keeps what Lem no longer needs."""

    keep_days: Annotated[
        int,
        msgspec.Meta(
            ge=1, description="state.keep_days: a whole number of days, 1 or more"
        ),
    ] = KEEP_DAYS


class Ask(Table, frozen=True, kw_only=True):
    """`[ask]` of the home file: the defaults of the question page of Lem 0.4.19, which is gone.
    A home file that holds it still loads, Lem does not change it, and nothing reads it; `lem
    doctor` names it as a note (`cli/doctor/old_settings.py`). Release 0.4.29 or later may drop
    the class and the table."""

    style: Annotated[
        Style,
        msgspec.Meta(
            description='ask.style: "refined", "minimal", "bold" or "terminal"'
        ),
    ] = "refined"
    size: Annotated[
        Words | int,
        msgspec.Meta(description='ask.size: a percent of the pane, "auto" or "full"'),
    ] = "auto"
    review: Annotated[
        Review,
        msgspec.Meta(
            description='ask.review: "auto", "always", "never", true or false'
        ),
    ] = "auto"
    browser: Annotated[bool, msgspec.Meta(description="ask.browser: true or false")] = (
        False
    )
    status: Annotated[
        Statuses,
        msgspec.Meta(
            description='ask.status: {asking = ["blocked"], answered = ["active"]}'
        ),
    ] = msgspec.field(
        default_factory=lambda: {"asking": ("blocked",), "answered": ("active",)}
    )
