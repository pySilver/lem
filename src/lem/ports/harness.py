"""The `Harness` port: the coding agent that runs a seat, and what its transcripts say (the
design's part 4); and `Turns`, who wrote a prompt of a session, which the correction worker asks
before anything is sent.

A transcript counts for a task by the rule of part 3: read across every task's sessions file and
summary, each path once, by its first prompt, and by the recorded task when the prompt names
none. `transcripts_by_task` gives that rule's answer for every task of the workspace in one
pass, for a look over all its tasks at once; `transcripts` gives one task's.
"""

from typing import TYPE_CHECKING, Literal, Protocol

from lem.records.base import Frozen, Moment, Slug

if TYPE_CHECKING:
    from pathlib import Path


class Seat(Frozen, frozen=True, kw_only=True):
    """An agent, its model and its effort, as `agent/model:effort` names it."""

    agent: str
    model: str | None = None
    effort: str | None = None


class Missing(Frozen, frozen=True, kw_only=True):
    """A seat that cannot run here: the kind of error, and what the agent said."""

    error: Literal["missing", "login", "tokens", "model"]
    said: str | None = None


class Transcript(Frozen, frozen=True, kw_only=True):
    """A transcript of a task's session: its path and session id."""

    path: str
    claude: str
    agent: str = "claude"

    @property
    def session_id(self) -> str:
        """The harness session id, stored under the original wire key."""
        return self.claude


class Limit(Frozen, frozen=True, kw_only=True):
    """A turn that ended on the plan's usage limit (a 429): the moment of the record that ended
    it (None when its time does not read), and the model whose limit it met, when its words
    name one (None for a limit of the plan's session or week, which names none)."""

    at: Moment | None = None
    model: str | None = None


class Signs(Frozen, frozen=True, kw_only=True):
    """The signs of work of a session: its newest sign, a shell command that runs, whether a
    turn runs or ended, the moment that turn ended (None while it runs or no record decides),
    the plan limit that ended it (None for a turn that ended on anything else, or runs),
    whether its process could be read, whether the record that decides the turn is an API
    error, the limit's or another (a `server_error`), and whether it is an interrupt (the
    owner's Esc). The newest sign comes from the transcript and can be known with `read=False`;
    the turn, its end, its limit, its API error and its interrupt only when the process
    reads."""

    sign: Moment | None = None
    shell: bool = False
    turn: Literal["runs", "ended"] | None = None
    ended: Moment | None = None
    read: bool = True
    limit: Limit | None = None
    api_error: bool = False
    interrupted: bool = False


class Tokens(Frozen, frozen=True, kw_only=True):
    """The tokens a task's transcripts spent, and what could not be read."""

    input: int = 0
    output: int = 0
    cache_read: int = 0
    cache_write: int = 0
    sessions: int = 0
    subagents: int = 0
    missing: int = 0
    unread: int = 0


class Harness(Protocol):
    """Launch a seat, read its transcripts, and tell the release of the plugin a session
    launched here loads (`plugin_dir` where the project loads no installed plugin)."""

    def launch(
        self, seat: Seat, brief: str, cwd: Path, plugin_dir: Path | None
    ) -> str: ...
    def transcripts(self, task: Slug) -> tuple[Transcript, ...]: ...
    def transcripts_by_task(self) -> dict[Slug, tuple[Transcript, ...]]: ...
    def signs(self, transcript: Transcript) -> Signs: ...
    def tokens(self, transcripts: tuple[Transcript, ...]) -> Tokens: ...
    def available(self, seat: Seat) -> Missing | None: ...
    def plugin_release(self, plugin_dir: Path, agent: str = "claude") -> str: ...


# Who wrote a prompt: a person, the agent's machinery (a scheduler, a peer, a plugin, a task's
# notification, Lem's first message to a task's session), or not known yet, since the
# transcript does not show the prompt.
type Origin = Literal["person", "machine", "unseen"]


class Turns(Protocol):
    """Who wrote a prompt of a session, by the session's transcript: the prompt whose id is
    `prompt_id`, or with no id the newest prompt when its words are `words`."""

    def origin(self, transcript: Path, prompt_id: str | None, words: str) -> Origin: ...
