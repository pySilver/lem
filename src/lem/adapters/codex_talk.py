"""The owner's conversation in the exact current Codex CLI thread, before or during a task, and
the messages he typed there, the proof of his typed word on a command in his name
(`own_turns`), with what Lem wrote there about the thread's task (`placing`): its launch brief, or
a brainstorm's brief, as the thread's first prompt (`claude_transcript.holder`), and the
session-start hook's mark at each start, which Codex keeps as a `developer` message whose
`content_item_kinds` is `hooks.additional_context`, for a hook that prints plain text and one
that prints JSON alike; a resume appends its mark to the same rollout (codex-cli 0.177.3,
2026-12-14; `hooks/start_mark.py`)."""

from dataclasses import dataclass, field
from datetime import datetime
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import UUID

import msgspec

from lem.adapters import (
    claude_talk,
    claude_transcript,
    codex_messages,
    codex_rollout,
    codex_start,
    codex_turns,
)
from lem.hooks import codex_transcript, start_mark
from lem.kernel.errors import Refusal
from lem.model.owner.placed import Named, Placing
from lem.ports.said import Said

if TYPE_CHECKING:
    from collections.abc import Mapping

# The kind of a message that holds a hook's context.
HOOKED = "hooks.additional_context"
# The kind of a rollout's row that holds a message.
RESPONSE = "response_item"
# The start of each kind of the user's input in a message.
PROMPTED = "user."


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

    def typed(self) -> bool:
        """Whether the owner typed a message of the rows taken so far."""
        return any(turn.who == "owner" for turn in self.turns)

    def take(self, row: codex_rollout.Row) -> None:
        """A new turn closes the previous conversation until a human prompt opens one."""
        if row.kind == "event_msg":
            self.triggers.remember(row)
            event = codex_rollout.decoded(row.payload, codex_rollout.Event)
            if event and event.kind == "task_started":
                self.attending = False
        elif row.kind == RESPONSE:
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
    for row in rows_of(path):
        reader.take(row)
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


def rows_of(path: Path) -> list[codex_rollout.Row]:
    """The records of the rollout `path`; refused when it does not read."""
    try:
        with path.open("rb") as stream:
            return list(codex_rollout.rows(stream))
    except OSError as error:
        raise Refusal(
            "no-transcript",
            f"cannot read {path}: {error}",
            "the owner gives the new session the talk by hand",
        ) from error


def placing(environ: Mapping[str, str]) -> Placing:
    """What Lem wrote about its task into the Codex CLI thread this command runs in: the task
    its launch brief and its marks name, and whether its first mark, before any prompt, is the
    mark of a session with no task (`model/owner/placed.py`)."""
    return placing_in(own_transcript(environ))


def placing_in(path: Path) -> Placing:
    """What Lem wrote about its task into the rollout `path`. Any prompt before the first mark
    makes that mark no mark of the thread's first start, whoever sent the prompt: one the owner
    typed, one the mailbox queued, a picture, a goal, or one whose origin Lem cannot tell, as a
    thread's first prompt reads in a process that resumed the thread
    (`codex_start.holds_without_prompt`). A resume's mark of a session with no task is then no
    standing word."""
    marks = Marks()
    for row in rows_of(path):
        marks.take(row)
    return Placing(names=tuple(marks.names), free=marks.free is True)


@dataclass
class Marks:
    """What Lem wrote about the thread's task, read row by row: the tasks it named, whether the
    first mark is of a session with no task before any prompt (None before the first mark),
    whether the thread's first message is past, and whether a prompt is past."""

    names: list[Named] = field(default_factory=list)
    free: bool | None = None
    opened: bool = False
    prompted: bool = False

    def take(self, row: codex_rollout.Row) -> None:
        """Take the launch brief of the thread's first message, each prompt and each mark."""
        said = codex_messages.message(row) if row.kind == RESPONSE else None
        if said is not None and not self.opened:
            self.names.extend(launched(row, said.words))
        self.opened = self.opened or said is not None
        self.prompted = self.prompted or prompt_in(row)
        task = mark_of(row)
        if task is None:
            return
        if self.free is None:
            self.free = not task and not self.prompted
        if task:
            self.names.append(Named(at=row.timestamp, task=task))


def prompt_in(row: codex_rollout.Row) -> bool:
    """Whether `row` is a prompt of the thread, whoever sent it: a `user` message with a kind of
    the user's input (`user.text`, `user.image`, `user.goal`), or one whose kinds do not read.
    The context Codex writes in the user's role (`agents_md.instructions`,
    `environments.environment_context`) is none."""
    if row.kind != RESPONSE:
        return False
    given = codex_rollout.decoded(row.payload, codex_messages.Input)
    if given is None or given.kind != "message" or given.role != codex_messages.USER:
        return False
    meta = codex_rollout.decoded(given.metadata, codex_messages.Metadata)
    if meta is None:
        return True
    return any(kind.startswith(PROMPTED) for kind in meta.content_item_kinds)


def mark_of(row: codex_rollout.Row) -> str | None:
    """The task the session-start hook's mark in `row` names (empty for a session with no
    task); None for a row that holds no mark."""
    if row.kind != RESPONSE:
        return None
    given = codex_rollout.decoded(row.payload, codex_messages.Input)
    if given is None or given.kind != "message" or given.role != "developer":
        return None
    meta = codex_rollout.decoded(given.metadata, codex_messages.Metadata)
    hooked = meta is not None and set(meta.content_item_kinds) == {HOOKED}
    if not hooked:
        return None
    return start_mark.named("\n".join(part.text for part in given.body))


def launched(row: codex_rollout.Row, words: str) -> tuple[Named, ...]:
    """The task Lem's launch brief, or a brainstorm's brief, `words` names, at the moment of
    `row`, with its kind; none for other words. A brainstorm's companion holds the task of its
    brief for the brainstorm's own acts only (`placed.briefed`), so the owner's word typed there
    proves no other act."""
    named = claude_transcript.holder(words)
    if named is None:
        return ()
    return (Named(at=row.timestamp, task=named.task, brief=named.brief),)
