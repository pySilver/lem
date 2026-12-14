"""A task whose decision waits for the owner, and the command in his name run in this process
through the command's own tree, as the task's session runs it
(`docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md`, task 3): a task stopped at
breaker 1, a task whose criteria wait for his yes with Lem's ask of them put in the session or
not put at all, and a task of the interview with one question asked in the session.

The moments are the clock's of the case, read once (`NOW`): what Lem put to him is ten minutes
old, a turn he typed after it five, and one before it fifteen. His Inbox is a fake that every
command binds (`wiring.adapter`), and the other ports are fakes too, so that no page's process is
stopped and no forge is called.
"""

from dataclasses import dataclass
from datetime import timedelta
from typing import TYPE_CHECKING, Any

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.owner_turns import Session
from fakes.plannotator import FakePlannotator
from fakes.ports import fake_ports
from fakes.records import record
from lem.app import wiring
from lem.kernel import clock
from lem.model.decisions import breaker
from lem.records.decisions import Breaker
from lem.store import places, tasks
from unit.asks import world
from unit.landing.owner_word import hermetic, lem

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import datetime
    from pathlib import Path

    import pytest

    from lem.ports.place import Place
    from lem.records.record import Record

SLUG = world.SLUG
NOW = clock.now()
ASKED = NOW - timedelta(minutes=10)
AFTER = NOW - timedelta(minutes=5)
BEFORE = NOW - timedelta(minutes=15)
WHAT = "the export's column"


@dataclass
class Shaped:
    """The workspace's checkout, the owner's Inbox and the task's session."""

    checkout: Path
    inbox: FakePlannotator
    talk: Session

    @property
    def state(self) -> Path:
        return self.checkout / places.STATE

    def record(self) -> Record:
        return tasks.read(self.state, SLUG)

    def raw(self) -> str:
        """The task's record as its file holds it."""
        return (places.task_folder(self.state, SLUG) / "task.json").read_text()

    def run(self, capsys: pytest.CaptureFixture[str], *argv: str) -> dict[str, Any]:
        """`lem ARGV` in the main checkout, in this process: its envelope and exit code."""
        return lem(capsys, self.checkout, *argv)


def shaped(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Shaped:
    """A workspace in `tmp_path` with its fakes bound and the task's session on record, which
    Lem launched before anything was put to the owner."""
    hermetic(monkeypatch)
    checkout = world.workspace(tmp_path / "shop")
    (checkout / ".lem" / "settings.toml").write_text('[branch]\nbase = "main"\n')
    inbox = FakePlannotator(session=world.SESSION)
    adapter = wiring.adapter

    def bound(module: str, place: Place) -> object:
        return inbox if module == "lem.adapters.plannotator" else adapter(module, place)

    monkeypatch.setattr(wiring, "adapter", bound)
    git = ModelGit(checkout=checkout)
    ports = fake_ports(git, LocalForge(remote=git))
    monkeypatch.setattr(wiring, "bound", lambda place: ports)
    monkeypatch.chdir(tmp_path)
    talk = Session(config=tmp_path / "claude", cwd=checkout, task=SLUG)
    for name, value in talk.environ().items():
        monkeypatch.setenv(name, value)
    return Shaped(checkout=checkout, inbox=inbox, talk=talk)


def launched(made: Shaped) -> None:
    """Lem's launch line of the task's session, before anything was put to the owner, and the
    session on record; the task must be on record first."""
    made.talk.launched(BEFORE - timedelta(minutes=5))
    made.talk.recorded(made.state, BEFORE - timedelta(minutes=5))


def stopped(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Shaped:
    """The task stopped at breaker 1 at `ASKED`, its cause the criteria, waiting for the
    owner's help, start again or drop."""
    made = shaped(tmp_path, monkeypatch)
    folder = places.task_folder(made.state, SLUG)
    tripped = Breaker(
        id=1,
        at=ASKED,
        cause="criteria",
        what=WHAT,
        document="breaker-1.md",
        handoff="handoff.md",
    )
    building = record(SLUG, status="building", branch=f"feat/{SLUG}")
    why = breaker.CAUSES["criteria"]
    tasks.create(
        made.state, breaker.tripped(building, breaker=tripped, why=why, now=ASKED)
    )
    folder.mkdir(parents=True, exist_ok=True)
    launched(made)
    return made


def criteria_wait(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, asked: bool, text: str = ""
) -> Shaped:
    """The task's criteria waiting for the owner's yes, its `criteria.md` the one criterion of
    the fast track (or `text`), and with `asked` Lem's ask of them put in the session at
    `ASKED`: a line, or for a standard track's set a page."""
    made = shaped(tmp_path, monkeypatch)
    world.criteria_task(made.checkout, text or SMALL)
    launched(made)
    if asked:
        claude = made.talk.claude
        put_at(
            monkeypatch,
            ASKED,
            lambda: world.put_criteria(made.checkout, SLUG, claude, made.inbox),
        )
    return made


def interview(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Shaped, str]:
    """The task in its interview with one question asked in the session at `ASKED`, "Keep the
    empty cell for a missing note?", Yes or No: the question's key `ASK/1`."""
    made = shaped(tmp_path, monkeypatch)
    world.task(made.checkout)
    launched(made)
    path = world.ask_file(tmp_path / "drafts", world.LINE_ASK)
    done = put_at(
        monkeypatch, ASKED, lambda: world.put_ask(made.checkout, made.inbox, path)
    )
    return made, f"{done.ask}/1"


def put_at[T](
    monkeypatch: pytest.MonkeyPatch, moment: datetime, act: Callable[[], T]
) -> T:
    """`act`, with the clock of Lem's app at `moment`."""
    with monkeypatch.context() as patched:
        patched.setattr(clock, "now", lambda: moment)
        return act()


SMALL = """## Acceptance criteria

Size: small, because it is one word of the README.

1. The README says receive, not recieve.
"""
