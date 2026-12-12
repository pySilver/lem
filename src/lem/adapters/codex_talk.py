"""The owner's conversation in the exact current Codex CLI thread, before or during a task, and
the messages he typed there, the proof of his typed word on a command in his name
(`own_turns`)."""

from dataclasses import dataclass, field
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import UUID

import msgspec

from lem.adapters import (
    claude_talk,
    codex_messages,
    codex_rollout,
    codex_start,
    codex_turns,
)
from lem.hooks import codex_transcript
from lem.kernel.errors import Refusal
from lem.ports.said import Said

if TYPE_CHECKING:
    from collections.abc import Mapping


def own_transcript(environ: Mapping[str, str]) -> Path:
    """Find one rollout with the native thread UUID, never the newest session in a checkout."""
    identity = environ.get("CODEX_THREAD_ID", "")
    try:
        thread = str(UUID(identity))
    except ValueError as error:
        raise Refusal(
            "no-codex-session",
            "CODEX_THREAD_ID names no Codex thread",
            "the owner runs lem session talk inside the Codex CLI session of the request",
        ) from error
    name = environ.get("CODEX_HOME")
    home = Path(name) if name else Path(environ["HOME"]) / ".codex"
    paths = list((home / "sessions").glob(f"*/*/*/rollout-*-{thread}.jsonl"))
    if len(paths) == 1 and belongs(paths[0], thread):
        return paths[0]
    raise Refusal(
        "no-transcript",
        f"no unique root CLI transcript for thread {thread} in {home}",
        "the owner gives the new session the talk by hand",
    )


def belongs(path: Path, thread: str) -> bool:
    """Refuse a child, an unrelated file and any unrecognized source."""
    meta = codex_rollout.header(path)
    if meta is None or meta.id != thread or meta.parent_thread_id:
        return False
    return (
        meta.thread_source == "user"
        and codex_rollout.decoded(meta.source, str) == "cli"
    )


@dataclass
class Reader:
    """Keep the owner's words and the public replies in that same turn."""

    triggers: codex_turns.Triggers
    turns: list[claude_talk.Turn] = field(default_factory=list)
    attending: bool = False
    unknown: bool = False

    def take(self, row: codex_rollout.Row) -> None:
        """A new turn closes the previous conversation until a human prompt opens one."""
        if row.kind == "event_msg":
            self.triggers.remember(row)
            event = codex_rollout.decoded(row.payload, codex_rollout.Event)
            if event and event.kind == "task_started":
                self.attending = False
        elif row.kind == "response_item":
            self.response(row)

    def response(self, row: codex_rollout.Row) -> None:
        """Only native human text or the public assistant response goes into the talk."""
        said = codex_messages.message(row)
        if said is not None:
            origin = self.triggers.origin(self.triggers.heard(said))
            self.unknown |= origin == "unseen"
            self.attending = origin == "person"
            if self.attending:
                self.turns.append(
                    claude_talk.Turn(
                        who="owner", at=row.timestamp.isoformat(), text=said.words
                    )
                )
        elif self.attending:
            words = codex_transcript.visible(msgspec.json.decode(row.payload))
            if words:
                self.turns.append(
                    claude_talk.Turn(
                        who="lem", at=row.timestamp.isoformat(), text=words
                    )
                )


def talk(environ: Mapping[str, str]) -> tuple[claude_talk.Turn, ...]:
    """Read the thread of the command. Do not silently drop initial words with unknown origin."""
    path = own_transcript(environ)
    reader = Reader(codex_turns.Triggers(partial(codex_start.typed_first, path)))
    try:
        with path.open("rb") as stream:
            for row in codex_rollout.rows(stream):
                reader.take(row)
    except OSError as error:
        raise Refusal(
            "no-transcript",
            f"cannot read {path}: {error}",
            "the owner gives the new session the talk by hand",
        ) from error
    if reader.unknown and not reader.turns:
        raise Refusal(
            "transcript-origin",
            "Codex cannot tell who supplied the first turn",
            "the owner repeats the request as a new message in the same open Codex session",
        )
    return tuple(reader.turns)


def own_turns(environ: Mapping[str, str]) -> tuple[Said, ...]:
    """Each message the owner typed in the Codex CLI thread this command runs in, a turn he
    opened or a text he typed into a running one, in order, read as `talk` reads them: Lem's
    launch brief, a turn the mailbox recipe queued and a text of unknown origin are none of his
    (`app/owner/word_typed.py`). Refused when the command runs in no thread whose rollout Lem
    can read."""
    turns = talk(environ)
    thread = str(UUID(environ["CODEX_THREAD_ID"]))
    return tuple(
        Said(
            channel="typed",
            at=datetime.fromisoformat(turn.at),
            text=turn.text,
            session=thread,
        )
        for turn in turns
        if turn.who == "owner" and turn.at
    )
