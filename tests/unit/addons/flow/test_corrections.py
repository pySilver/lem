"""The correction queue: the worker on the correction the hook writes, the machine's switch, and
what a retro reads and records (`main`: tests/unit/test_corrections.py and tests/lem-machine.sh,
`corrections.py`).

The waiting correction is written by the hook's own writer (`lem.hooks.handoff.correction`, the
bytes tests/hooks/test_corrections.py checks), and Jev is a stand-in transport of `httpx`.
"""

import ast
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING

import httpx
import pytest

from fakes.command import lem
from lem.adapters import judge_jev_ask
from lem.addons.corrections import queue, worker
from lem.hooks import handoff
from lem.kernel import folders
from lem.kernel.errors import Refusal
from unit.task.spaces import refusal, workspace

if TYPE_CHECKING:
    from lem.records.corrections import Correction


NOW = datetime(2026, 11, 25, 10, 0, tzinfo=UTC)
PROMPT = "never push without asking"
HOOKS = Path(__file__).resolve().parents[4] / "src" / "lem" / "hooks"


class Jev:
    """A stand-in for Jev: each request it was sent, and the score it gives."""

    def __init__(self, score: float | None) -> None:
        self.score = score
        self.sent: list[dict[str, object]] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        self.sent.append(body)
        if self.score is None:
            return httpx.Response(500)
        answer = {"lesson": {"type": "noul", "noul": self.score}}
        return httpx.Response(200, json={"answers": answer})

    def asker(self, key: str | None = "a-key") -> judge_jev_ask.Asker:
        transport = httpx.MockTransport(self)
        return judge_jev_ask.Asker(
            key=key, url="https://jev", model="m", transport=transport
        )


def home(
    folder: Path, machine: str | None = "[corrections]\ncollect = true\n"
) -> dict[str, str]:
    """A home folder of this Lem with the machine file `machine`; its environment."""
    made = folder / "lem"
    made.mkdir(parents=True)
    (made / folders.MARKER).write_bytes(folders.FORM)
    if machine is not None:
        (made / "machine.toml").write_text(machine)
    return {"XDG_CONFIG_HOME": str(folder), "HOME": str(folder)}


def waiting(state: Path, prompt: str = PROMPT, session: str = "c1") -> Path:
    """The correction the hook writes into the waiting folder."""
    folder = state / queue.WAITING
    folder.mkdir(exist_ok=True)
    path = folder / f"{len(list(folder.iterdir()))}-1.json"
    path.write_bytes(handoff.correction(session, str(state.parents[1]), prompt, ""))
    return path


def queued(state: Path, *entries: Correction) -> None:
    for one in entries:
        queue.appended(state / queue.QUEUE, one)


def test_with_no_yes_of_the_machine_nothing_is_sent_and_the_words_leave_no_file(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path / "repo").state
    old = tmp_path / "old" / "lem"
    old.mkdir(parents=True)
    (old / "machine.toml").write_text("[corrections]\ncollect = true\n")
    homes = (
        home(tmp_path / "none", None),
        home(tmp_path / "no", "[corrections]\ncollect = false\n"),
        home(tmp_path / "bad", "[corrections]\ncollect = true\nsend = true\n"),
        home(tmp_path / "broken", "[corrections"),
        {"XDG_CONFIG_HOME": str(old.parent)},
        {"XDG_CONFIG_HOME": "relative"},
    )
    jev = Jev(0.9)
    for environ in homes:
        path = waiting(state)
        done = worker.worked(path, environ, NOW, jev.asker())
        assert (done.queued, done.why) == (False, "the machine says no to the queue")
        assert not path.exists()
    assert jev.sent == []
    assert not (state / queue.QUEUE).exists()


def test_the_repositorys_own_yes_sends_nothing(tmp_path: Path) -> None:
    settings = '[branch]\nbase = "main"\n[corrections]\ncollect = true\n'
    where = workspace(tmp_path / "repo", settings=settings)
    jev = Jev(0.9)
    done = worker.worked(
        waiting(where.state), home(tmp_path / "config", None), NOW, jev.asker()
    )
    assert done.queued is False
    assert jev.sent == []
    refused = refusal(lem("corrections", "list", cwd=where.checkout))
    assert "corrections" in refused["why"]


@pytest.mark.parametrize("team_exists", [False, True])
def test_the_worker_checks_the_origin_worktree_before_it_sends(
    tmp_path: Path, *, team_exists: bool
) -> None:
    where = workspace(tmp_path / "repo")
    gitdir = where.checkout / ".git" / "worktrees" / "older"
    gitdir.mkdir(parents=True)
    (gitdir / "commondir").write_text("../..\n")
    older = tmp_path / "older"
    (older / "sub").mkdir(parents=True)
    (older / ".git").write_text(f"gitdir: {gitdir}\n")
    (older / ".lem").mkdir()
    team = older / ".lem" / "settings.toml"
    team.write_text("")
    path = waiting(where.state)
    path.write_bytes(handoff.correction("c1", str(older / "sub"), PROMPT, ""))
    if not team_exists:
        team.unlink()

    jev = Jev(0.99)
    done = worker.worked(path, home(tmp_path / "config"), NOW, jev.asker())
    assert done.queued is team_exists
    assert bool(jev.sent) is team_exists
    assert not path.exists()


@pytest.mark.parametrize("redirected", [False, True])
def test_the_worker_refuses_waiting_files_outside_the_workspace_queue(
    tmp_path: Path, *, redirected: bool
) -> None:
    where = workspace(tmp_path / "repo")
    archive = where.lem / "archive"
    archive.mkdir()
    stray = waiting(archive)
    path = stray
    if redirected:
        (where.state / queue.WAITING).symlink_to(stray.parent, target_is_directory=True)
        path = where.state / queue.WAITING / stray.name
    jev = Jev(0.9)
    with pytest.raises(Refusal) as caught:
        worker.worked(path, home(tmp_path / "config"), NOW, jev.asker())
    assert caught.value.code == "not-waiting"
    assert stray.is_file()
    assert not jev.sent


def imported(path: Path) -> set[str]:
    """The modules a file imports."""
    tree = ast.parse(path.read_text())
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
    return names


def test_the_hooks_reach_no_writer_of_lems_home(tmp_path: Path) -> None:
    lems = {
        name
        for path in HOOKS.glob("*.py")
        for name in imported(path)
        if name.split(".")[0] == "lem"
    }
    assert lems <= {"lem.hooks"} | {
        name for name in lems if name.startswith("lem.hooks.")
    }
    assert not any(name.startswith(("lem.settings", "lem.store")) for name in lems)
    assert tmp_path.is_dir()
