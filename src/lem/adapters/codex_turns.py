"""Attribute a prompt to its Codex turn. A queue wake also has the role user and user provenance.

The CLI 0.175.0 writes the trigger on task_started, and the turn id and provenance on
response_item. A CLI argument can also start a user turn. Lem's launch brief never counts
as the owner's words. Missing attribution stays unknown.
"""

from typing import TYPE_CHECKING, Literal

import msgspec

from lem.adapters import claude_prompts, codex_messages, codex_rollout, codex_start
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from pathlib import Path

    from lem.ports.harness import Origin

UNKNOWN: Literal["unseen"] = "unseen"
MACHINE: Literal["machine"] = "machine"
USER = "user"


class Attribution(Frozen, frozen=True, kw_only=True):
    """The source of the native turn."""

    turn_trigger: str


class Start(Frozen, frozen=True, kw_only=True):
    """A turn's native identity and trigger."""

    kind: str = msgspec.field(name="type")
    turn_id: str
    turn_attribution: Attribution


def origin_of(trigger: str | None, words: str) -> Origin:
    """Lem's initial briefs and wake cues cannot carry an owner's answer."""
    if claude_prompts.BRIEFED.fullmatch(words) or words.startswith(
        claude_prompts.REVIEWER
    ):
        return MACHINE
    if trigger == USER:
        return "person"
    return (
        MACHINE
        if trigger in {"queue", "exec", "goal", "guardian_review", "subagent"}
        else UNKNOWN
    )


class CodexTurns:
    """The Turns port on the Codex CLI. Unknown or child-session input carries no authority."""

    def origin(self, transcript: Path, prompt_id: str | None, words: str) -> Origin:
        """Match text and id, or the latest attributed text if the caller has no id."""
        meta = codex_rollout.header(transcript)
        if meta is None:
            return UNKNOWN
        if meta.parent_thread_id or meta.thread_source != USER:
            return MACHINE
        if codex_rollout.decoded(meta.source, str) != "cli":
            return UNKNOWN
        try:
            with transcript.open("rb") as stream:
                return lookup(
                    stream,
                    prompt_id,
                    words,
                    lambda: codex_start.typed_first(transcript),
                )
        except OSError:
            return UNKNOWN


class Triggers:
    """The first turn needs proof that the CLI received no initial argument."""

    def __init__(self, typed_first: Callable[[], bool]) -> None:
        self.typed_first = typed_first
        self.by_turn: dict[str, str] = {}

    def remember(self, row: codex_rollout.Row) -> None:
        """Keep native turn attribution, and distinguish the ambiguous first user turn."""
        start = codex_rollout.decoded(row.payload, Start)
        if start is not None and start.kind == "task_started":
            trigger = start.turn_attribution.turn_trigger
            if not self.by_turn and trigger == USER:
                trigger = "initial"
            self.by_turn[start.turn_id] = trigger

    def origin(self, said: codex_messages.Message) -> Origin:
        """Consult the process only for an ambiguous first message."""
        trigger = self.by_turn.get(said.turn)
        if trigger == "initial" and origin_of(None, said.words) != MACHINE:
            trigger = USER if self.typed_first() else None
        return origin_of(trigger, said.words)


def lookup(
    lines: Iterable[bytes],
    prompt_id: str | None,
    words: str,
    typed_first: Callable[[], bool],
) -> Origin:
    """Match the exact turn and native trigger. Without an id use the latest attributed text."""
    triggers = Triggers(typed_first)
    latest: codex_messages.Message | None = None
    for row in codex_rollout.rows(lines):
        if row.kind == "event_msg":
            triggers.remember(row)
        elif row.kind == "response_item":
            latest = matching(row, prompt_id) or latest
    return triggers.origin(latest) if latest and latest.words == words else UNKNOWN


def matching(
    row: codex_rollout.Row, prompt_id: str | None
) -> codex_messages.Message | None:
    """The attributed message when its turn matches the requested one."""
    said = codex_messages.message(row)
    return said if prompt_id is None or (said and said.turn == prompt_id) else None
