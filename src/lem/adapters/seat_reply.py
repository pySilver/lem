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


class Output(Frozen, frozen=True, kw_only=True):
    kind: str = msgspec.field(name="type")
    text: str | None = None


class Event(Frozen, frozen=True, kw_only=True):
    kind: str = msgspec.field(name="type")
    thread_id: str | None = None
    output: Output | None = msgspec.field(name="item", default=None)

    def message(self) -> str | None:
        """Only a completed agent message can supply final text."""
        if (
            self.kind == "item.completed"
            and self.output
            and self.output.kind == "agent_message"
        ):
            return self.output.text
        return None


class Claude(Frozen, frozen=True, kw_only=True):
    kind: str = msgspec.field(name="type")
    subtype: str
    is_error: bool
    session_id: str
    text: str = msgspec.field(name="result")


def claude(body: bytes) -> Reply:
    """Only Claude Code's successful result is a final message."""
    found = msgspec.json.decode(body, type=Claude)
    if found.kind != "result" or found.subtype != "success" or found.is_error:
        raise refused("Claude Code returned an unsuccessful turn")
    return completed(found.text, found.session_id)


def codex(body: bytes) -> Reply:
    """Codex writes diagnostics as items too. Only a completed turn supplies an answer."""
    thread, text = None, None
    ended = False
    for line in body.splitlines():
        event = msgspec.json.decode(line, type=Event)
        if event.kind == "thread.started":
            thread = event.thread_id
        text = event.message() or text
        if event.kind == "turn.failed":
            raise refused("Codex returned a failed turn")
        if event.kind == "turn.completed":
            ended = True
    if not ended:
        raise refused("Codex returned no completed turn")
    return completed(text, thread)
