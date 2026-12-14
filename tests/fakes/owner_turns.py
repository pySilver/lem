"""The Claude Code session a command in the owner's name runs from, as a test writes it: its
transcript under a `CLAUDE_CONFIG_DIR` of the test's own, Lem's launch line as its first prompt,
then each turn the owner typed, with its moment, and the environment of that session's Bash tool
(`CLAUDE_CODE_SESSION_ID`, `CLAUDE_CONFIG_DIR`, and `LEM_TASK` in a task's session).

A turn is written in the form Claude Code 2.1.337 writes a typed prompt (`claude_prompts.py`):
a `user` record, `turnOrigin` and `origin.kind` `human`, with its own `promptId`. A task's
session is on record in the task's `sessions.jsonl`, as the `session-start` hook writes it
(`records/sessions.py`), and the hook's mark at each start of the session names its task, or says
that it holds none, in the transcript (`marked`).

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
    from collections.abc import Mapping
    from datetime import datetime
    from pathlib import Path

    from lem.app.owner.word import Act
    from lem.records.owner_word import OwnerWord

SESSION = "5f0c1e9a-7b2d-4c3e-9a1f-0d2b3c4e5f60"
# How Claude Code writes a record's moment.
STAMP = "%Y-%m-%dT%H:%M:%S.000Z"
# What the owner typed for an act in his name in a case of another rule.
SAID = "go ahead"
# The session-start hook's mark of a task's session, and of a session that holds no task: the
# one form the hook writes and the reader of the transcript reads.
MARK_OF = "lem: the session of the task {slug}"
NO_TASK_MARK = "lem: a session with no task"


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

    def marked(
        self, at: datetime, source: str, task: str | None, *, printed: bool = False
    ) -> None:
        """The session-start hook's mark at a start of the session from `source` (`startup`,
        `resume`, `clear`, `compact`): the line of context that names the task `task`, or says
        that the session holds no task. Claude Code keeps a SessionStart hook's plain output
        as an `attachment` record of type `hook_success` with `hookEvent` `SessionStart`
        (Claude Code 2.1.340 and 2.1.346, this Mac's transcripts, 2026-12-14), which no
        message the owner types can write. A hook that `printed` JSON, as Lem's hook prints it
        when it has a line for the owner, leaves that record with an empty `content`, then a
        `hook_additional_context` record whose `hookName` names no source and whose `content`
        lists the context (Claude Code 2.1.346, `claude -p` with such a hook, 2026-12-14)."""
        said = NO_TASK_MARK if task is None else MARK_OF.format(slug=task)
        output = said
        if printed:
            context = {"hookEventName": "SessionStart", "additionalContext": said}
            output = json.dumps({"hookSpecificOutput": context})
        self.write(
            self.started(
                at,
                {
                    "type": "hook_success",
                    "hookName": f"SessionStart:{source}",
                    "hookEvent": "SessionStart",
                    "content": "" if printed else said,
                    "stdout": f"{output}\n",
                    "stderr": "",
                    "exitCode": 0,
                },
            )
        )
        if printed:
            added = {
                "type": "hook_additional_context",
                "content": [said],
                "hookName": "SessionStart",
                "toolUseID": "SessionStart",
                "hookEvent": "SessionStart",
            }
            self.write(self.started(at, added))

    def started(
        self, at: datetime, attachment: Mapping[str, object]
    ) -> dict[str, object]:
        """A record of a session-start hook's `attachment` at `at`."""
        return {
            "type": "attachment",
            "isSidechain": False,
            "timestamp": at.strftime(STAMP),
            "cwd": str(self.cwd),
            "sessionId": self.claude,
            "uuid": f"start-{len(self.lines) + 1}",
            "attachment": attachment,
        }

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
        self.write(record)

    def write(self, record: Mapping[str, object]) -> None:
        """One record of the transcript, written at once."""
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
