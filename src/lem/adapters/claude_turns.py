"""The signs of work of a Claude Code transcript, for the `Harness` port on Claude Code
(`harness_claude`): its newest sign, and whether its turn runs, over its records newest first.

The newest sign is the `timestamp` of the newest `user` or `assistant` record that runs a turn,
never the file's time: a message that reaches an idle pane writes a `queue-operation` record and
runs none, and `attachment`, `system`, `cost-state`, `continued-in` and `api-request` records are
none either.

The turn is read from the newest decisive record that is not a subagent's (a sidechain). An
`assistant` record that stopped on a tool runs, but on the question widget, which asks the owner
and so ended; one that stopped on anything else (`end_turn`, `stop_sequence`, `refusal`,
`max_tokens`) ended, and one with no stop decides nothing. A `user` record that is an interrupt
ended; a local command's text and a compaction's summary decide nothing, since none runs a turn;
any other (a prompt, a tool's result, a task notification, a skill's text) runs. The turn comes
with the moment of the record that decides it, so that the one read of the transcript's end gives
the moment an ended turn ended (`claude_tail.newest_turn`); a subagent's record never gives it.

A turn that ended on the plan's usage limit ended on a reply Claude Code wrote in place of the
model's: an `assistant` record with `isApiErrorMessage` true whose `error` is `rate_limit` or
whose `apiErrorStatus` is 429, of the model `<synthetic>` and with the stop `stop_sequence`
(transcript `0170f481-…`, 2026-12-09T01:49:22Z; on the owner's Mac, 2026-12-11, all 189 records
with the `error` `rate_limit` held the status 429 and the model `<synthetic>`, and all 230 API
error records the stop `stop_sequence`). Its words name the model whose limit it met (`All
credentials for model claude-opus-5-5 are cooling down`), or none (`You've hit your session limit
· resets 1:30am`, 2026-10-16). Such a record ends the turn, also when it has no stop, and the
turn comes with that limit. A turn whose deciding record is any API error, the limit's or another
(a `server_error`), comes marked `api_error`, so that a turn that ended on the server's error
reads apart from one the model ended. A turn whose deciding record is an interrupt comes marked
`interrupted`, so that a turn the owner stopped reads apart from one the model ended: it says
nothing of the limit.

Three probes of 2026-11-23 over the 300 newest transcripts on the owner's Mac, Claude Code
2.1.294 to 2.1.330 (`signs.py` on `main`): the main thread's assistant records stopped 53,528
times on `tool_use`, 5,411 on `end_turn`, 29 on `stop_sequence`, 3 on null and 1 on `refusal`;
a `turn_duration` record followed 4,114 of 4,122 ended turns but none of 8 interrupts, so it is no
mark of an end; and Claude Code's own `status` in `sessions/PID.json` read `busy` for 4 of 26 live
sessions whose transcript had ended on `end_turn`, so it is no mark of a running turn.
"""

import re
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Literal, NamedTuple

from lem.ports.harness import Limit

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.adapters.claude_transcript import Entry

type Turn = Literal["runs", "ended"]

# The record types that are a turn of the session.
USER = "user"
TURNS = frozenset((USER, "assistant"))
# The question widget's tool: a turn that stops on it waits for the owner.
ASKS = "AskUserQuestion"
# The text a local command puts into a user record, and the one of an interrupt.
LOCAL = (
    "<command-name>",
    "<command-message>",
    "<command-args>",
    "<local-command-",
    "<bash-input>",
    "<bash-stdout>",
    "<bash-stderr>",
)
INTERRUPT = "[Request interrupted"
# The marks of a reply that stands for the plan limit's 429, and the words that name its model.
LIMITED = "rate_limit"
TOO_MANY = 429
COOLING = re.compile(r"\bfor model (?P<model>\S+) are cooling down")


class Decided(NamedTuple):
    """The newest turn: whether it runs or ended, the moment of the record that decides it (None
    when its time does not read), the plan limit that ended it (None for any other end), whether
    that record is an API error, the limit's or another, and whether it is an interrupt."""

    turn: Turn
    at: datetime | None
    limit: Limit | None = None
    api_error: bool = False
    interrupted: bool = False


def newest_sign(records: Iterable[Entry]) -> datetime | None:
    """The time of the newest record of `records`, newest first, that runs a turn."""
    turns = (each for each in records if is_turn(each))
    stamps = (moment(each.timestamp) for each in turns)
    return next((stamp for stamp in stamps if stamp is not None), None)


def moment(stamp: str | None) -> datetime | None:
    """The UTC moment of a record's time, to the second, or None for one that is not there or
    does not read: such a record gives no sign."""
    try:
        found = datetime.fromisoformat(stamp or "")
    except ValueError:
        return None
    zoned = found if found.tzinfo else found.replace(tzinfo=UTC)
    return zoned.astimezone(UTC).replace(microsecond=0)


def turn_of(records: Iterable[Entry]) -> Decided | None:
    """Whether the session's newest turn runs or ended, by its newest decisive record of
    `records`, newest first, with the moment of that record, the plan limit it stands for,
    whether it is an API error and whether it is an interrupt; None when no record decides."""
    own = (each for each in records if not each.sidechain)
    for entry in own:
        turn = assistant_turn(entry) or user_turn(entry)
        if turn:
            at = moment(entry.timestamp)
            return Decided(
                turn=turn,
                at=at,
                limit=limit_of(entry, at),
                api_error=is_api_error(entry),
                interrupted=is_interrupt(entry),
            )
    return None


def is_api_error(entry: Entry) -> bool:
    """Whether a record is a reply Claude Code wrote for an API error, the limit's or another."""
    return entry.kind == "assistant" and entry.api_error is True


def is_limit(entry: Entry) -> bool:
    """Whether a record is the reply Claude Code wrote for the plan limit's 429."""
    marked = entry.error == LIMITED or entry.status == TOO_MANY
    return is_api_error(entry) and marked


def limit_of(entry: Entry, at: datetime | None) -> Limit | None:
    """The plan limit a record stands for, at the moment `at`, with the model its words name;
    None for a record that is no such reply."""
    if not is_limit(entry):
        return None
    named = (COOLING.search(text) for text in texts_of(entry))
    found = next((each for each in named if each), None)
    return Limit(at=at, model=found["model"] if found else None)


def assistant_turn(entry: Entry) -> Turn | None:
    """What an `assistant` record says: it runs while it stopped on a tool but the question
    widget, and ended on any other stop; the plan limit's reply ended it also with no stop; None
    for another record, or another with no stop."""
    reason = entry.message.stop_reason if entry.message else None
    if entry.kind != "assistant" or not (reason or is_limit(entry)):
        return None
    body = entry.message.body if entry.message else None
    parts = body if isinstance(body, tuple) else ()
    calls = (part.name for part in parts if part.kind == "tool_use")
    asked = ASKS in calls
    return "runs" if reason == "tool_use" and not asked else "ended"


def user_turn(entry: Entry) -> Turn | None:
    """What a `user` record says: an interrupt ended the turn, a local command's text and a
    compaction's summary decide nothing, and any other record runs it."""
    if entry.kind != USER:
        return None
    if is_interrupt(entry):
        return "ended"
    return "runs" if is_turn(entry) else None


def is_interrupt(entry: Entry) -> bool:
    """Whether a record is the `user` record of an interrupt, which ends the turn."""
    said = texts_of(entry)
    stopped = any(text.startswith(INTERRUPT) for text in said)
    return stopped and entry.kind == USER


def is_turn(entry: Entry) -> bool:
    """Whether a record is a turn of the session: a `user` or `assistant` record, but a local
    command's text and a compaction's summary, which run none."""
    if entry.kind != USER:
        return entry.kind in TURNS
    texts = texts_of(entry)
    return not entry.compacted and not (texts and texts[0].startswith(LOCAL))


def texts_of(entry: Entry) -> tuple[str, ...]:
    """The text of a record's message: its content when that is a text, else each of its text
    parts."""
    body = entry.message.body if entry.message else None
    if isinstance(body, str):
        return (body,)
    parts = body or ()
    texts = (part.text for part in parts if part.kind == "text")
    return tuple(text for text in texts if text)
