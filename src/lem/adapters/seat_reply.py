"""Read the native result of a seat without forwarding its private or tool events."""

from uuid import UUID

import msgspec

from lem.kernel.errors import Refusal
from lem.records.base import Frozen


class Reply(Frozen, frozen=True, kw_only=True):
    """The native conversation and its final answer."""

    text: str
    session_id: str


def refused(why: str) -> Refusal:
    """A child that did not produce a usable answer cannot complete its seat."""
    return Refusal(
        "seat-run", why, "read the seat's error before the owner repeats the step"
    )


def completed(text: object, thread: object) -> Reply:
    """Require a native session and a final answer before the lead records success."""
    if not isinstance(text, str) or not text.strip():
        raise refused("the agent returned no final answer")
    if not isinstance(thread, str):
        raise refused("the agent returned no session id or final answer")
    try:
        session_id = str(UUID(thread))
    except ValueError as error:
        raise refused("the agent returned an invalid session id") from error
    return Reply(text=text, session_id=session_id)


# The words of a failed turn whose error carries no message.
NO_MESSAGE = "with no message"


class Output(Frozen, frozen=True, kw_only=True):
    kind: str = msgspec.field(name="type")
    text: str | None = None


class Failure(Frozen, frozen=True, kw_only=True):
    message: str | None = None


class Event(Frozen, frozen=True, kw_only=True):
    kind: str = msgspec.field(name="type")
    thread_id: str | None = None
    output: Output | None = msgspec.field(name="item", default=None)
    error: Failure | None = None

    def message(self) -> str | None:
        """Only a completed agent message can supply final text."""
        if (
            self.kind == "item.completed"
            and self.output
            and self.output.kind == "agent_message"
        ):
            return self.output.text
        return None

    def ended(self) -> bool:
        """Whether this event completes the turn; refused, with the message of Codex's own
        error, when it fails the turn."""
        if self.kind == "turn.failed":
            said = (self.error and self.error.message) or NO_MESSAGE
            raise refused(f"Codex returned a failed turn: {said}")
        return self.kind == "turn.completed"


class Claude(Frozen, frozen=True, kw_only=True):
    kind: str = msgspec.field(name="type")
    subtype: str
    is_error: bool
    session_id: str
    text: str = msgspec.field(name="result", default="")


def claude(body: bytes) -> Reply:
    """Only Claude Code's successful result is a final message. An unsuccessful one keeps
    Claude Code's own words, its result text or else its subtype, so that `lem seat failed`
    reads a usage limit in them."""
    found = msgspec.json.decode(body, type=Claude)
    if found.kind != "result" or found.subtype != "success" or found.is_error:
        said = found.text.strip() or found.subtype
        raise refused(f"Claude Code returned an unsuccessful turn: {said}")
    return completed(found.text, found.session_id)


def codex(body: bytes) -> Reply:
    """Codex writes diagnostics as items too. Only a completed turn supplies an answer; a
    failed one keeps the message of Codex's own error, so that `lem seat failed` reads a usage
    limit in it."""
    thread, text = None, None
    ended = False
    for line in body.splitlines():
        event = msgspec.json.decode(line, type=Event)
        if event.kind == "thread.started":
            thread = event.thread_id
        text = event.message() or text
        ended = event.ended() or ended
    if not ended:
        raise refused("Codex returned no completed turn")
    return completed(text, thread)
