"""The Claude Code session a command in the owner's name runs from, as a test writes it: its
transcript under a `CLAUDE_CONFIG_DIR` of the test's own, Lem's launch line as its first prompt,
then each turn the owner typed, with its moment, and the environment of that session's Bash tool
(`CLAUDE_CODE_SESSION_ID`, `CLAUDE_CONFIG_DIR`, and `LEM_TASK` in a task's session).

A turn is written in the form Claude Code 2.1.337 writes a typed prompt (`claude_prompts.py`):
a `user` record, `turnOrigin` and `origin.kind` `human`, with its own `promptId`. A task's
session is on record in the task's `sessions.jsonl`, as the `session-start` hook writes it
(`records/sessions.py`).

A case of another rule that runs an act in his name gives `heard` as the check of his word: his
word a minute after Lem put the act to him, as Lem would keep it, so that the case reaches the
rule it holds; the proof itself is the cases' of `tests/unit/owner/test_owner_word.py` and of the
commands'."""

import json
from dataclasses import dataclass, field
from datetime import timedelta
from typing import TYPE_CHECKING

from lem.records.sessions import SessionLine
from lem.store import places

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    from lem.app.owner.word import Act
    from lem.records.owner_word import OwnerWord

SESSION = "5f0c1e9a-7b2d-4c3e-9a1f-0d2b3c4e5f60"
# How Claude Code writes a record's moment.
STAMP = "%Y-%m-%dT%H:%M:%S.000Z"
# What the owner typed for an act in his name in a case of another rule.
SAID = "go ahead"


@dataclass
class Session:
    """One Claude Code session of the test: its config folder, its id, the folder it runs in,
    the task it holds (None for a session that holds no task), and its turns so far."""

    config: Path
    cwd: Path
    task: str | None
    claude: str = SESSION
    lines: list[str] = field(default_factory=list)

    @property
    def transcript(self) -> Path:
        """The session's transcript, where `claude_talk.own_transcript` finds it."""
        return self.config / "projects" / "-shop" / f"{self.claude}.jsonl"

    def launched(self, at: datetime) -> None:
        """Lem's first prompt of a task's session, which is Lem's and never the owner's."""
        slug = self.task or "none"
        said = f"Read {self.cwd}/.lem/state/tasks/{slug}/session.md and follow it."
        self.prompt(at, said)

    def typed(self, at: datetime, words: str) -> None:
        """A turn the owner typed at `at`."""
        self.prompt(at, words)

    def prompt(self, at: datetime, words: str) -> None:
        """One typed prompt, written at once."""
        record = {
            "type": "user",
            "timestamp": at.strftime(STAMP),
            "cwd": str(self.cwd),
            "sessionId": self.claude,
            "promptId": f"prompt-{len(self.lines) + 1}",
            "turnOrigin": "human",
            "origin": {"kind": "human"},
            "message": {"role": "user", "content": words},
        }
        self.lines.append(json.dumps(record))
        self.transcript.parent.mkdir(parents=True, exist_ok=True)
        self.transcript.write_text("\n".join(self.lines) + "\n", encoding="utf-8")

    def recorded(self, state: Path, at: datetime) -> None:
        """The task's session on record in its `sessions.jsonl`, as the hook writes it."""
        assert self.task is not None
        line = SessionLine(
            at=at,
            source="startup",
            claude=self.claude,
            transcript=str(self.transcript),
            task=self.task,
        )
        folder = places.task_folder(state, self.task)
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / "sessions.jsonl").open("a", encoding="utf-8") as lines:
            lines.write(json.dumps(line_of(line)) + "\n")

    def environ(self) -> dict[str, str]:
        """What the session's Bash tool carries: its id, its config folder and, in a task's
        session, the task."""
        found = {
            "CLAUDE_CODE_SESSION_ID": self.claude,
            "CLAUDE_CONFIG_DIR": str(self.config),
        }
        if self.task is not None:
            found["LEM_TASK"] = self.task
        return found


def line_of(line: SessionLine) -> object:
    """A session's line as JSON reads it."""
    import msgspec

    return msgspec.to_builtins(line)


def heard(act: Act) -> OwnerWord:
    """The owner's word for `act`, typed a minute after Lem put it to him, as Lem keeps it. The
    record is imported here, so that a file that imports this one starts on a commit without
    it."""
    from lem.records.owner_word import OwnerWord

    return OwnerWord(
        source="typed",
        quote=SAID,
        message=SAID,
        at=act.since + timedelta(minutes=1),
        session=SESSION,
    )
