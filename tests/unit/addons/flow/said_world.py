"""A repository where the owner wrote on each channel on 2026-12-07, for the cases of `lem
corrections said`: Claude Code's transcripts under a folder of its own, a stand-in `plannotator`
whose data folder holds the feedback index and whose Inbox gives one thread, and the task records
of Lem's own pages.

The record forms are those of the owner's machine on 2026-12-07: the transcripts of Claude Code
2.1.337 (the forms of `test_corrections_turn.FORMS`), the feedback index of Plannotator 0.29 (the
bundle of 2026-12-07T12:48:29Z, its `DELETION` on `docs/install.md`), the question tool's answer,
and the Inbox's list and thread.
"""

import json
import re
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING

from fakes.records import record
from lem.records.asks import Answer, Ask, Question
from lem.records.questions import Answer as WaitAnswer
from lem.records.questions import Question as Waited
from lem.store import places, tasks
from unit.addons.flow.test_corrections_turn import FORMS
from unit.plannotator.stand_in import status_of
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

SINCE = "2026-12-07T00:00:00Z"
TODAY = "2026-12-07T{0}.000Z"
TYPED = "no, the night takes one item"
SCHEDULED = "Read night-run.md whole, do its Watch steps"
LAUNCH = "Read /repo/.lem/state/tasks/gift-note/session.md and follow it."
TALK = "Read /repo/.lem/state/tasks/gift-note/talk-brief.md and follow it."
SPEC = {
    "questions": [{"id": "away", "prompt": "You leave the Mac. What should happen?"}]
}
INBOX_REPLY = "Merge it now, then release"
EXECUTABLE = 0o755
STAND_IN = """#!{python} -I
import json, sys
from pathlib import Path

here = Path(__file__).resolve().parent
plays = json.loads((here / "plays.json").read_text())
args = sys.argv[1:]
if args == ["data-dir"]:
    print(plays["data-dir"])
elif args[:2] == ["inbox", "status"]:
    sys.stdout.write(plays["status"])
    sys.exit(plays.get("status-code", 0))
else:
    given = json.loads(sys.stdin.read())
    key = "thread" if "thread_id" in given else "list"
    sys.stdout.write(json.dumps(plays[key]))
"""


def at(clock: str) -> str:
    """A moment of 2026-12-07 as a transcript writes it."""
    return TODAY.format(clock)


def prompt(words: str, when: str, cwd: Path, form: str = "typed") -> dict[str, object]:
    """A `user` record that opens a turn, in the form of `form`, in the folder `cwd`."""
    return {
        "type": "user",
        "timestamp": when,
        "cwd": str(cwd),
        "sessionId": "s-main",
        "message": {"role": "user", "content": words},
        **FORMS[form],
    }


def queued(
    words: object, when: str, cwd: Path, kind: str = "human"
) -> dict[str, object]:
    """An `attachment` record of a message sent while a turn ran, from `kind`, in the form of
    Claude Code 2.1.335 (line 13029 of a transcript of the owner's, 2026-12-07)."""
    message = {
        "type": "queued_command",
        "prompt": words,
        "commandMode": "prompt",
        "origin": {"kind": kind},
        "timestamp": when,
    }
    if kind == "human":
        message["humanTurn"] = True
    return {
        "type": "attachment",
        "isSidechain": False,
        "attachment": message,
        "timestamp": when,
        "cwd": str(cwd),
        "sessionId": "s-main",
    }


def called(call: str, given: dict[str, object]) -> dict[str, object]:
    """An `assistant` record with one tool call."""
    use = {"type": "tool_use", "id": call, "name": "Bash", "input": given}
    return {"type": "assistant", "message": {"content": [use]}}


def result(call: str, text: str, when: str, cwd: Path) -> dict[str, object]:
    """A `user` record with the result of the call `call`."""
    part = {"type": "tool_result", "tool_use_id": call, "content": text}
    return {
        "type": "user",
        "timestamp": when,
        "cwd": str(cwd),
        "sessionId": "s-main",
        "message": {"content": [part]},
    }


def answered(page: str, key: str, labels: list[str], text: str | None = None) -> str:
    """The question tool's answer, as it prints it."""
    pick: dict[str, object] = {"selected": ["x"], "labels": labels}
    if text:
        pick["text"] = text
    return json.dumps(
        {"status": "answered", "answers": {key: pick}, "pageID": page}, indent=1
    )


@dataclass(frozen=True, kw_only=True)
class World:
    """The repository, its workspace, Claude Code's folder and the stand-in's folder."""

    root: Path
    where: places.Workspace

    @property
    def checkout(self) -> Path:
        """The main checkout."""
        return self.where.checkout

    @property
    def claude(self) -> Path:
        """Claude Code's folder."""
        return self.root / "claude"

    @property
    def bin(self) -> Path:
        """The folder of the stand-in `plannotator`."""
        return self.root / "bin"

    @property
    def data(self) -> Path:
        """Plannotator's data folder."""
        return self.root / "plannotator"

    def environ(self, path: str = "/usr/bin:/bin") -> dict[str, str]:
        """The environment of a read: Claude Code's folder, and the stand-in first on PATH."""
        return {"CLAUDE_CONFIG_DIR": str(self.claude), "PATH": f"{self.bin}:{path}"}

    def transcript(self, folder: Path, name: str, *records: dict[str, object]) -> Path:
        """A transcript of Claude Code for sessions started in `folder`."""
        project = self.claude / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(folder))
        project.mkdir(parents=True, exist_ok=True)
        path = project / f"{name}.jsonl"
        path.write_text("".join(json.dumps(one) + "\n" for one in records))
        return path

    def index(self, project: str, *bundles: object) -> None:
        """Plannotator's feedback index of `project`."""
        folder = self.data / "feedback" / project
        folder.mkdir(parents=True, exist_ok=True)
        lines = "".join(json.dumps(one) + "\n" for one in bundles)
        (folder / "index.jsonl").write_text(lines)

    def plays(self, **plays: object) -> None:
        """What the stand-in `plannotator` answers: its data folder and its Inbox."""
        self.bin.mkdir(parents=True, exist_ok=True)
        program = self.bin / "plannotator"
        program.write_text(STAND_IN.format(python=sys.executable))
        program.chmod(EXECUTABLE)
        given = {"data-dir": str(self.data), "status": status_of("running"), **plays}
        (self.bin / "plays.json").write_text(json.dumps(given))


def world(root: Path) -> World:
    """An empty repository with Lem set up, and nothing written on any channel."""
    return World(root=root, where=workspace(root / "repo"))


def repository(folder: Path) -> Path:
    """A repository of its own in `folder`."""
    (folder / ".git").mkdir(parents=True)
    return folder


def worktree(checkout: Path, slug: str) -> Path:
    """A task's worktree of `checkout`, as git keeps one: its `.git` names its own folder in the
    checkout's, which names the shared one."""
    own = checkout / ".git" / "worktrees" / slug
    own.mkdir(parents=True)
    (own / "commondir").write_text("../..\n")
    folder = checkout / ".lem" / "worktrees" / slug
    folder.mkdir(parents=True)
    (folder / ".git").write_text(f"gitdir: {own}\n")
    return folder


def sessions(found: World) -> None:
    """The owner's sessions: the main one with his words, a scheduled prompt, a page's answer
    in two forms, Lem's own page and folders of other repositories; a task's session; the plan
    talk's pair."""
    checkout = found.checkout
    other = repository(found.root / "other")
    nested = repository(checkout / "vendor" / "clone")
    spec = found.root / "q2.json"
    spec.write_text(json.dumps({"prompt": "Which word starts a task?"}))
    output = found.root / "tasks" / "b1.output"
    found.transcript(
        checkout,
        "s-main",
        prompt("old words", "2026-12-06T23:59:59.000Z", checkout),
        prompt(SCHEDULED, at("01:00:00"), checkout, "scheduled"),
        prompt(TYPED, at("10:00:00"), checkout),
        prompt("words of another repository", at("10:01:00"), other),
        prompt("words of a nested clone", at("10:02:00"), nested),
        called("w1", {"file_path": "/tmp/q1.json", "content": json.dumps(SPEC)}),
        called("t1", {"command": "huddle /tmp/q1.json --timeout 600"}),
        result(
            "t1",
            answered("P1", "away", ["It waits"], "and tell me"),
            at("11:00:00"),
            checkout,
        ),
        called("t2", {"command": "cat /tmp/answer.json"}),
        result(
            "t2",
            answered("P1", "away", ["It waits"], "and tell me"),
            at("11:05:00"),
            checkout,
        ),
        called("t3", {"command": f"huddle {spec} --timeout 86400"}),
        result(
            "t3",
            f"Command running in background with ID: b1. Output is being written to: {output}",
            at("12:00:00"),
            checkout,
        ),
        called("t4", {"file_path": str(output)}),
        result(
            "t4",
            "\n".join(
                f"{n}\t{line}"
                for n, line in enumerate(
                    answered("P2", "answer", ["--auto"]).splitlines(), 1
                )
            ),
            at("12:30:00"),
            checkout,
        ),
        called("t5", {"command": "lem ask page gift-note q1"}),
        result(
            "t5",
            json.dumps(
                {"ok": True, "result": json.loads(answered("P9", "q", ["Merge"]))}
            ),
            at("12:40:00"),
            checkout,
        ),
    )
    task_folder = worktree(checkout, "gift-note")
    found.transcript(
        task_folder,
        "s-task",
        prompt(LAUNCH, at("09:00:00"), task_folder),
        prompt("land it", at("09:30:00"), task_folder),
    )
    found.transcript(
        checkout,
        "s-talk",
        prompt(TALK, at("13:00:00"), checkout),
        prompt("keep the hour", at("13:10:00"), checkout),
    )


def notes(found: World) -> None:
    """His notes: a bundle on two documents of the repository with a comment, a deletion and a
    note on another repository's document; an older page; an answer on Lem's own page; a note
    on an agent's message; and a page of one document filed under another project's name."""
    checkout = found.checkout
    asked = checkout / ".lem/state/tasks/gift-note/ask/q1/page-1/page.md"
    bundle = {
        "ts": "2026-12-07T12:48:29.559Z",
        "surface": "annotate-bundle",
        "target": {
            "documents": [
                {"path": str(checkout / "docs/index.md")},
                {"path": str(checkout / "docs/install.md")},
            ]
        },
        "annotations": [
            {
                "type": "COMMENT",
                "text": "Too many commands",
                "originalText": "/lem status",
                "documentPath": str(checkout / "docs/index.md"),
            },
            {
                "type": "DELETION",
                "originalText": "task picker to open a task board",
                "documentPath": str(checkout / "docs/install.md"),
            },
            {
                "type": "COMMENT",
                "text": "elsewhere",
                "originalText": "x",
                "documentPath": str(found.root / "other/README.md"),
            },
        ],
    }
    older = {
        "ts": "2026-12-06T10:00:00.000Z",
        "target": {"filePath": str(checkout / "docs/flow.md")},
        "annotations": [{"type": "COMMENT", "text": "yesterday"}],
    }
    lems = {
        "ts": "2026-12-07T14:00:00.000Z",
        "target": {"filePath": str(asked)},
        "annotations": [
            {
                "type": "COMMENT",
                "text": "Answer: Yes",
                "originalText": "Go?",
                "questionAnswer": {"key": "q-1", "selected": ["Yes"]},
            }
        ],
    }
    last = {
        "ts": "2026-12-07T14:30:00.000Z",
        "surface": "annotate-last",
        "target": {"agent": {"session": "s-main"}},
        "annotations": [{"type": "comment", "text": "pasted back"}],
    }
    found.index("lem", bundle, older, lems, last)
    plan = {
        "ts": "2026-12-07T15:00:00.000Z",
        "target": {"filePath": str(checkout / "docs/plans/p.md")},
        "annotations": [
            {
                "type": "COMMENT",
                "text": "Shorter, please",
                "originalText": "A long line",
            }
        ],
    }
    found.index("_unknown", plan)


def inbox(found: World) -> None:
    """The Inbox: one thread of the project with his reply of the day after an agent's
    question."""
    row = {
        "thread_id": "msg_0",
        "thread_name": "Lem: release 0.4.26",
        "last_person_message_id": "msg_2",
        "last_at": "2026-12-07T10:47:30.302Z",
        "last_person_at": "2026-12-07T10:47:30.302Z",
    }
    agent = {
        "id": "msg_1",
        "author": {"kind": "agent"},
        "body": "What do I do with #242?",
        "reply_to": None,
        "created_at": "2026-12-07T10:40:00.000Z",
    }
    reply = {
        "id": "msg_2",
        "author": {"kind": "person"},
        "body": INBOX_REPLY,
        "reply_to": "msg_1",
        "created_at": "2026-12-07T10:47:30.302Z",
    }
    found.plays(
        list={"threads": [row]},
        thread={"thread": {"thread_id": "msg_0", "messages": [agent, reply]}},
    )


def pages(found: World) -> None:
    """The task records: an answer on Lem's page to an ask and one from the Inbox, and the
    criteria wait's answer on its page with a note and one from the terminal."""
    moment = datetime(2026, 12, 7, 9, 45, tzinfo=UTC)
    on_page = Question(
        number=1,
        block="question",
        prompt="Merge now?",
        options=("Merge", "Wait"),
        state="answered",
        answer=Answer(
            words="Merge",
            picked=("Merge",),
            note="before noon",
            source="page",
            at=moment,
        ),
    )
    by_inbox = Question(
        number=2,
        block="question",
        prompt="Release?",
        options=("Yes",),
        state="answered",
        answer=Answer(words="Yes", picked=("Yes",), source="inbox", at=moment),
    )
    ask = Ask(
        id="q1",
        kind="page",
        path="ask/q1.md",
        digest="d",
        title="Merge",
        thread="lem gift-note",
        idempotency_key="k",
        asked=moment,
        questions=(on_page, by_inbox),
    )
    wait = Waited(
        id="w1",
        topic="criterion",
        question="Are the criteria right?",
        options=("yes", "no"),
        asked=moment,
        answer=WaitAnswer(
            option="yes",
            label="Yes, the criteria hold",
            note="say 45 minutes",
            source="session",
            at=moment,
            came="page",
        ),
    )
    typed = Waited(
        id="w2",
        topic="criterion",
        question="Again?",
        options=("yes",),
        asked=moment,
        answer=WaitAnswer(
            option="yes", label="Yes", source="session", at=moment, came="typed"
        ),
    )
    tasks.create(
        found.where.state, record("gift-note", asks=(ask,), questions=(wait, typed))
    )


def everywhere(root: Path) -> World:
    """The repository with his words on every channel."""
    found = world(root)
    sessions(found)
    notes(found)
    inbox(found)
    pages(found)
    return found
