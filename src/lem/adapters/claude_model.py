"""The model a Claude Code session runs, as its transcript gives it, for `lem session place`
(`app/sessions/shape_place.py`).

The model of a turn is `message.model` of a record of `"type": "assistant"` (Claude Code 2.1.x on
the owner's Mac, read on 2026-12-11), and the session's model is that of its newest such record.
A subagent's record (`isSidechain`) is no turn of this session, and a record of the model
`<synthetic>` is one Claude Code writes itself, not a model's answer: 103 of 924 transcripts of
one repository held one (counted with `grep -l` on 2026-12-11), so both are passed over. A line
that is no such record is passed over too.
"""

from typing import TYPE_CHECKING

import msgspec

if TYPE_CHECKING:
    from pathlib import Path

# The model Claude Code names on a record it wrote itself, with no model's answer in it.
SYNTHETIC = "<synthetic>"


class Answer(msgspec.Struct, frozen=True, kw_only=True):
    """An assistant's message, as far as its model."""

    model: str | None = None


class Turn(msgspec.Struct, frozen=True, kw_only=True):
    """One record of the transcript, as far as the model of an assistant's turn."""

    kind: str = msgspec.field(default="", name="type")
    sidechain: bool = msgspec.field(default=False, name="isSidechain")
    message: Answer | None = None


def newest_model(transcript: Path) -> str | None:
    """The model of the newest assistant turn of the transcript `transcript`, or None when no
    turn names one."""
    for line in reversed(transcript.read_bytes().split(b"\n")):
        found = model_of(line)
        if found is not None:
            return found
    return None


def model_of(line: bytes) -> str | None:
    """The model of one line's record when it is an assistant turn of this session that a model
    answered, else None."""
    if not line.strip():
        return None
    try:
        turn = msgspec.json.decode(line, type=Turn)
    except msgspec.DecodeError:
        return None
    if turn.kind != "assistant" or turn.sidechain or turn.message is None:
        return None
    model = (turn.message.model or "").strip()
    return model if model and model != SYNTHETIC else None
