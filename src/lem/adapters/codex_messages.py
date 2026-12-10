"""Attributed Codex user text, past context injected by the harness or a skill."""

from typing import TYPE_CHECKING, NamedTuple

import msgspec

from lem.adapters import claude_transcript, codex_rollout
from lem.records.base import Frozen

if TYPE_CHECKING:
    from pathlib import Path

USER = "user"
TYPE = "type"


class Block(Frozen, frozen=True, kw_only=True):
    """One response item content block."""

    kind: str = msgspec.field(name=TYPE)
    text: str = ""


class Input(Frozen, frozen=True, kw_only=True):
    """A model input with the optional native metadata that attributes the text."""

    kind: str = msgspec.field(name=TYPE)
    role: str = ""
    body: tuple[Block, ...] = msgspec.field(default=(), name="content")
    metadata: msgspec.Raw = msgspec.field(
        default=msgspec.Raw(b"null"),
        name="internal_chat_message_metadata_passthrough",
    )


class Provenance(Frozen, frozen=True, kw_only=True):
    """The source of one block of text."""

    kind: str = msgspec.field(name=TYPE)


class Part(Frozen, frozen=True, kw_only=True):
    """Content block metadata from Codex."""

    provenance: Provenance


class Metadata(Frozen, frozen=True, kw_only=True):
    """Attribution for one response item."""

    turn_id: str
    content_item_kinds: tuple[str, ...]
    content_item_metadata: tuple[Part, ...]


class Message(NamedTuple):
    """A user text received and the turn to which it belongs."""

    turn: str
    words: str


def message(row: codex_rollout.Row) -> Message | None:
    """Only user text, with matching native metadata for each input block."""
    received = codex_rollout.decoded(row.payload, Input)
    if received is None or received.role != USER or received.kind != "message":
        return None
    meta = codex_rollout.decoded(received.metadata, Metadata)
    if meta is None or not received.body:
        return None
    size = len(received.body)
    text = all(part.kind == "input_text" for part in received.body)
    sources = tuple(part.provenance.kind for part in meta.content_item_metadata)
    if (
        not text
        or meta.content_item_kinds != ("user.text",) * size
        or sources != (USER,) * size
    ):
        return None
    return Message(meta.turn_id, "\n".join(part.text for part in received.body))


def task_named(path: Path) -> str | None:
    """The first attributed prompt can name the task that launched a fork's original thread."""
    try:
        with path.open("rb") as stream:
            messages = (
                message(row)
                for row in codex_rollout.rows(stream)
                if row.kind == "response_item"
            )
            first = next((entry for entry in messages if entry), None)
    except OSError:
        return None
    match = claude_transcript.LAUNCH.fullmatch(first.words) if first else None
    return match["slug"] if match else None
