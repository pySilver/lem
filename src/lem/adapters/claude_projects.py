"""The transcripts of a repository's Claude Code sessions, and the newest reply of a model in
any transcript of the Mac.

Claude Code keeps a session's transcript as `projects/NAME/ID.jsonl` under `CLAUDE_CONFIG_DIR`,
else `~/.claude`, with NAME the folder the session started in, each character but a letter or a
digit written as `-`: `/Users/me/lem/.lem/worktrees/fix` is `-Users-me-lem--lem-worktrees-fix`
(read in the owner's folder of Claude Code 2.1.337, 2026-12-07). No file maps a repository to
these folders, so the folders of a checkout are the one named for it and each whose name starts
with that name and a `-`: its worktrees under `.lem/worktrees/`, its subfolders, and a sibling
folder whose name starts the same, which the check of each record's `cwd` leaves out. Those
transcripts (`transcripts`) leave out a session that started outside the checkout, and a
subagent's transcript, in a folder below a session's, which holds no words of the owner.

The newest reply (`newest_reply`) is the one read that crosses every project folder: whether a
model answers again after the plan limit, in any session of the Mac, a subagent's too. It opens
only the transcripts whose file changed at a moment or after it, reads each from its end until a
record older than that moment, and reads of a record its type, its time, whether it is an API
error and its model, and nothing else.
"""

import re
from contextlib import closing
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

import msgspec

from lem.adapters import claude_tail, claude_turns

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Mapping
    from datetime import datetime

    from lem.records.base import Moment

# Each character Claude Code writes as `-` in a project folder's name.
UNNAMED = re.compile(r"[^A-Za-z0-9]")
# The transcripts of the Mac's sessions and of their subagents, under `projects`.
EVERY = ("*/*.jsonl", "*/*/subagents/agent-*.jsonl")
# The model of a reply Claude Code wrote itself, an API error's or another's: no model's reply.
SYNTHETIC = "<synthetic>"


class Said(msgspec.Struct, frozen=True, kw_only=True):
    """Of a record's message, its model alone."""

    model: str | None = None


class Stamp(msgspec.Struct, frozen=True, kw_only=True):
    """Of a record, its type, its time, whether it stands for an API error, and its message's
    model: no word of it."""

    kind: str = msgspec.field(default="", name="type")
    timestamp: str | None = None
    api_error: object = msgspec.field(default=False, name="isApiErrorMessage")
    message: Said | None = None


class Reply(NamedTuple):
    """A model's reply: its moment, its model, and the transcript that holds it."""

    at: datetime
    model: str
    path: Path


def home_of(environ: Mapping[str, str]) -> Path:
    """The folder of Claude Code's own files: `CLAUDE_CONFIG_DIR`, else `~/.claude`."""
    named = environ.get("CLAUDE_CONFIG_DIR")
    if named:
        return Path(named)
    return Path(environ.get("HOME", "~")).expanduser() / ".claude"


def transcripts(home: Path, checkout: Path, since: Moment | None) -> tuple[Path, ...]:
    """The transcripts of the sessions of `checkout` under `home`, each changed at `since` or
    after it, oldest first; none when Claude Code keeps no project folder there. A folder Lem
    cannot list raises `OSError`."""
    found = [
        path for folder in folders(home, checkout) for path in folder.glob("*.jsonl")
    ]
    floor = since.timestamp() if since else float("-inf")
    changed = sorted((path.stat().st_mtime, path) for path in found)
    return tuple(path for when, path in changed if when >= floor)


def folders(home: Path, checkout: Path) -> list[Path]:
    """The project folders under `home` named for `checkout` or for a folder under it."""
    projects = home / "projects"
    if not projects.is_dir():
        return []
    name = UNNAMED.sub("-", str(checkout))
    return [
        one
        for one in sorted(projects.iterdir())
        if one.name == name or one.name.startswith(f"{name}-")
    ]


def newest_reply(
    home: Path, models: frozenset[str | None], since: datetime
) -> Reply | None:
    """The newest reply after `since` of a model of `models`, any model when `models` holds None,
    in any transcript under `home`'s `projects` folder whose file changed at `since` or after
    it; None when there is none. A reply is an `assistant` record that is no API error and that
    names its model. A folder Lem cannot list and a file it cannot read give no reply:
    `Path.glob` passes over a folder it cannot list and raises nothing (Python 3.14.3, the
    polish pass's probe of 2026-12-11)."""
    projects = home / "projects"
    floor = since.timestamp()
    paths = (path for pattern in EVERY for path in projects.glob(pattern))
    changed = (path for path in paths if modified(path) >= floor)
    found = (file_reply(path, models, since) for path in changed)
    # A reply compares by its moment first.
    return max(filter(None, found), default=None)


def modified(path: Path) -> float:
    """The time the file last changed; minus infinity for one that went before it was read."""
    try:
        return path.stat().st_mtime
    except OSError:
        return float("-inf")


def file_reply(
    path: Path, models: frozenset[str | None], since: datetime
) -> Reply | None:
    """The newest reply after `since` of a model of `models` in the transcript at `path`, read
    from its end until a record older than `since`; None when it has none or does not read."""
    lines = claude_tail.tail_lines(path)
    try:
        with closing(lines):
            return reply_in(stamps(lines), models, since, path)
    except OSError:
        return None


def stamps(lines: Iterable[bytes]) -> Iterator[Stamp]:
    """Each line that is a record, in the order of `lines`, read as it is reached."""
    decoded = (stamp_of(line) for line in lines if line.strip())
    return (one for one in decoded if one is not None)


def stamp_of(line: bytes) -> Stamp | None:
    """What a line says of its record, or None for a line that is no record."""
    try:
        return msgspec.json.decode(line, type=Stamp)
    except msgspec.DecodeError:
        return None


def reply_in(
    records: Iterable[Stamp], models: frozenset[str | None], since: datetime, path: Path
) -> Reply | None:
    """The first reply of a model of `models` in `records`, newest first, that is newer than
    `since`; None once a record older than `since` comes first. A record whose time does not
    read is passed over."""
    for record in records:
        at = claude_turns.moment(record.timestamp)
        if at is None:
            continue
        if at < since:
            return None
        model = model_of(record, models)
        if model and at > since:
            return Reply(at=at, model=model, path=path)
    return None


def model_of(record: Stamp, models: frozenset[str | None]) -> str | None:
    """The model of a record that is a reply of a model of `models`, any model when `models`
    holds None; None for any other record."""
    model = record.message.model if record.message else None
    if (
        record.kind != "assistant"
        or record.api_error is True
        or model in {None, SYNTHETIC}
    ):
        return None
    return model if None in models or model in models else None
