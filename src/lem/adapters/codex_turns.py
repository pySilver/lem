"""Attribute a prompt to its Codex turn. A queue wake also has the role user and user provenance.

The CLI 0.175.0 writes the trigger on task_started, and the turn id and provenance on
response_item. A CLI argument can also start a user turn. A queued line waits for the running
turn's end and starts a turn of its own, so the first attributed text of a turn takes the turn's
trigger. A later text in the same turn joined it while it ran (Codex's steer, typed into the
composer): it is the owner's, whatever started the turn (codex-cli 0.177.1, 2026-12-11, every
user message of the trial's lead rollouts). Lem's launch brief never counts as the owner's words.
Missing attribution stays unknown.
"""

from typing import TYPE_CHECKING, Literal, NamedTuple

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


class Heard(NamedTuple):
    """An attributed text, and whether it joined a turn that an earlier text had opened."""

    said: codex_messages.Message
    joined: bool


class Triggers:
    """A turn's first attributed text takes the turn's trigger, and a later one is a steer.

    Codex writes no trigger of its own on a steer: it joins the running turn. So the text that
    opens a turn is judged by the turn's trigger, and the first turn needs proof that the CLI
    received no initial argument. A text that joins a turn whose start the rollout shows is
    the owner's, unless its words are Lem's. A turn whose start the rollout does not show
    keeps every text in it unknown.
    """

    def __init__(self, typed_first: Callable[[], bool]) -> None:
        self.typed_first = typed_first
        self.by_turn: dict[str, str] = {}
        self.opened: set[str] = set()

    def remember(self, row: codex_rollout.Row) -> None:
        """Keep native turn attribution, and distinguish the ambiguous first user turn."""
        start = codex_rollout.decoded(row.payload, Start)
        if start is not None and start.kind == "task_started":
            trigger = start.turn_attribution.turn_trigger
            if not self.by_turn and trigger == USER:
                trigger = "initial"
            self.by_turn[start.turn_id] = trigger

    def heard(self, said: codex_messages.Message) -> Heard:
        """Read each attributed text in the rollout's order, so the first of a turn is known."""
        joined = said.turn in self.opened
        self.opened.add(said.turn)
        return Heard(said, joined=joined)

    def origin(self, heard: Heard) -> Origin:
        """A steer is typed; consult the process only for an ambiguous first message."""
        said = heard.said
        trigger = self.by_turn.get(said.turn)
        if heard.joined and trigger is not None:
            return origin_of(USER, said.words)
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
    latest: Heard | None = None
    for row in codex_rollout.rows(lines):
        if row.kind == "event_msg":
            triggers.remember(row)
        elif row.kind == "response_item":
            latest = matching(triggers, row, prompt_id) or latest
    if latest is None or latest.said.words != words:
        return UNKNOWN
    return triggers.origin(latest)


def matching(
    triggers: Triggers, row: codex_rollout.Row, prompt_id: str | None
) -> Heard | None:
    """The attributed message when its turn matches the requested one."""
    said = codex_messages.message(row)
    if said is None:
        return None
    heard = triggers.heard(said)
    return heard if prompt_id is None or said.turn == prompt_id else None
