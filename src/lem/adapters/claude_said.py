"""The `SessionWords` port on Claude Code: what the owner typed in a repository's sessions
(`claude_typed`) and his answers on the question pages that reached them (`claude_page_reads`),
read from the transcripts of the repository's project folders (`claude_projects`).

It reads files of this machine and sends nothing. With no project folder of Claude Code, the
owner does not use it here, and it gives nothing; a folder or a transcript that does not read is
one line of `problems`, and the other transcripts still answer.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.adapters import claude_projects, claude_transcript, claude_typed
from lem.adapters.claude_page_reads import Pages
from lem.adapters.said_reach import Window, Within
from lem.ports.said import Heard

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from lem.ports.said import Said
    from lem.records.base import Moment

CHANNELS = "typed and page"


@dataclass(frozen=True, kw_only=True, slots=True)
class ClaudeSaid:
    """The owner's words in the Claude Code sessions of the main checkout `checkout`, with
    Claude Code's folder from `environ`."""

    checkout: Path
    environ: Mapping[str, str]

    def heard(self, since: Moment | None) -> Heard:
        """What he typed and answered in the sessions since `since`."""
        home = claude_projects.home_of(self.environ)
        try:
            paths = claude_projects.transcripts(home, self.checkout, since)
        except OSError as error:
            return Heard(problems=(unread(home / "projects", error),))
        reading = Reading(
            window=Window(since=since), within=Within(checkout=self.checkout)
        )
        for path in paths:
            reading.read(path)
        return Heard(entries=tuple(reading.entries), problems=tuple(reading.problems))


@dataclass(kw_only=True, slots=True)
class Reading:
    """One read of the transcripts: its window and its repository, the answers listed so far
    by page and key, and what it found."""

    window: Window
    within: Within
    listed: set[tuple[str, str]] = field(default_factory=set)
    entries: list[Said] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)

    def read(self, path: Path) -> None:
        """Keep his words in the transcript `path`, or the line that says it does not read."""
        try:
            lines = path.read_bytes().splitlines()
        except OSError as error:
            self.problems.append(unread(path, error))
            return
        task = claude_transcript.task_named(path)
        pages = Pages(
            window=self.window, within=self.within, task=task, listed=self.listed
        )
        self.entries += claude_typed.typed_in(lines, self.window, self.within, task)
        self.entries += pages.read(lines)


def unread(path: Path, error: OSError) -> str:
    """The line of `problems` for `path`, which did not read."""
    why = error.strerror or str(error)
    return f"{CHANNELS}: {path} does not read: {why}"
