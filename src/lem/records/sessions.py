"""One line of `tasks/SLUG/sessions.jsonl`: a session of a task, Claude Code's or Codex's, as the
`session-start` hook appends it. A hook never writes `task.json`."""

from typing import Literal

import msgspec

from lem.records.base import Frozen, Moment, Slug

# The form of a line that this release writes; a reader skips a line of another form.
VERSION = 1


class SessionLine(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """A session started: when, from what (`startup`, `resume`, `clear`, `compact`, `fork`), its
    agent's id (under the key `claude`, which the release before reads) and transcript, its
    agterm pane, the task it was started for, its agent, a Codex lead's seat, and whether its
    start saw the launch mark. Every field is written, its form too, but `seat`, which only a
    Codex lead's line has."""

    version: int = msgspec.field(default=VERSION, name="v")
    at: Moment
    source: Literal["startup", "resume", "clear", "compact", "fork"]
    claude: str
    transcript: str
    pane: str | None = None
    task: Slug
    agent: str = "claude"
    # The seat a Codex lead's launch line names (`LEM_SEAT`); None on a line of Claude Code's,
    # and on a line of the release before, which writes no `seat`.
    seat: str | None = None
    # Whether the session that the task's session started under it wrote the line, a review
    # round's agent or a seat's worker (`hooks/session.py:child_of`); None on a line of the
    # release before, and on a here open's line, which write none. Only the rule of an open of
    # the release before reads it (`app/sessions/reply_line.py`).
    child: bool | None = None
    # Whether the start saw the launch mark and hid it from the agent's commands
    # (`hooks/session.py:exports`): the task's own session in an open of its launch. False on a
    # here open's line; None on a line of the release before, which writes none.
    launch: bool | None = None

    @property
    def session_id(self) -> str:
        """The harness session id, stored under the original wire key."""
        return self.claude
