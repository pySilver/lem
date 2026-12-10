"""Whether a person typed the message of a waiting correction, read in the session's transcript
by the worker before anything is sent: a scheduled prompt, a peer's or a plugin's, a task's
notification and Lem's first message to a task's session never reach Jev.

The hook's event names no origin of a prompt, and a hook must stay fast, so the hook keeps its
text test and this one runs in the detached worker. Claude Code writes the transcript after the
hook fires, and may lag, so the worker waits for the prompt up to WAIT_SECONDS. A prompt that
never shows, or a correction whose file names no transcript (one of the release before), is
judged as the owner's words, as before this test, and one note of the queue's log says so: a
wrong guess is a judgment, never a drop.
"""

import math
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec

from lem.adapters import claude_turn_origin, codex_turns
from lem.addons.corrections import queue
from lem.records.corrections import Correction, Waiting

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.ports.harness import Origin, Turns
    from lem.records.base import Moment

# How long the worker waits for the transcript to show the prompt: a guess of a few seconds,
# which no session waits for, since the worker runs detached.
WAIT_SECONDS = 5.0
STEP_SECONDS = 0.5
MACHINE = (
    "no person typed it: the session's transcript gives it to the agent's machinery"
)


@dataclass(frozen=True, kw_only=True, slots=True)
class Look:
    """Where the worker reads who wrote a prompt, and how it waits between two reads."""

    turns: Turns = field(default_factory=claude_turn_origin.ClaudeTurns)
    pause: Callable[[float], object] = time.sleep
    wait: float = WAIT_SECONDS


def look_for(agent: str) -> Look:
    """Use the transcript format named by the hook."""
    return Look(turns=codex_turns.CodexTurns()) if agent == "codex" else Look()


def waiting_of(body: bytes) -> Waiting:
    """Where the turn of the waiting file `body` is; nothing for a file of the release before,
    or one whose keys do not read, whose turn the worker cannot see."""
    try:
        return msgspec.json.decode(body, type=Waiting)
    except msgspec.DecodeError:
        return Waiting()


def origin_of(waiting: Waiting, words: str, look: Look) -> Origin:
    """Who wrote the message `words`: read again every STEP_SECONDS until the transcript shows
    it or the wait is over, then once more by its words alone, in case the transcript names
    the prompt by another id than the hook's."""
    if not waiting.transcript:
        return "unseen"
    transcript = Path(waiting.transcript)
    for _ in range(math.ceil(look.wait / STEP_SECONDS)):
        found = look.turns.origin(transcript, waiting.prompt_id, words)
        if found != "unseen":
            return found
        look.pause(STEP_SECONDS)
    found = look.turns.origin(transcript, waiting.prompt_id, words)
    if found == "unseen" and waiting.prompt_id and waiting.agent == "claude":
        return look.turns.origin(transcript, None, words)
    return found


def unseen(correction: Correction, waiting: Waiting, now: Moment) -> queue.LogLine:
    """The note of the queue's log for a message judged with no sight of its turn."""
    if waiting.transcript:
        why = f"the transcript did not show the turn within {WAIT_SECONDS:g} seconds"
    else:
        why = "the hook named no transcript"
    note = f"{why}; the message was judged as the owner's words"
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    return queue.LogLine(at=stamp, session=correction.session, note=note)
