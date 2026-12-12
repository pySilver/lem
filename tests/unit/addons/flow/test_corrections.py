"""The correction queue: the worker on the correction the hook writes, and the machine's switch
(`main`: tests/unit/test_corrections.py and tests/lem-machine.sh, `corrections.py`).

The waiting correction is written by the hook's own writer (`lem.hooks.handoff.correction`, the
bytes tests/hooks/test_corrections.py checks), and Jev is a stand-in transport of `httpx`.
"""

import ast
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

import httpx
import msgspec
import pytest

from fakes.command import lem
from lem.adapters import judge_jev_ask
from lem.adapters import judge_jev_wire as wire
from lem.addons.corrections import question, queue, worker
from lem.hooks import handoff
from lem.hooks import main as hook_main
from lem.kernel import folders
from lem.kernel.errors import Refusal
from lem.records.corrections import Correction
from unit.task.spaces import refusal, workspace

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
    path.write_bytes(
        handoff.correction({"session_id": session}, str(state.parents[1]), prompt)
    )
    return path


def queued(state: Path, *entries: Correction) -> None:
    for one in entries:
        queue.appended(state / queue.QUEUE, one)


@pytest.mark.parametrize(("size", "asked"), [(32_000, True), (32_001, False)])
def test_a_request_of_32000_bytes_goes_to_jev_and_one_byte_more_is_queued_unjudged(
    tmp_path: Path, *, size: int, asked: bool
) -> None:
    state = workspace(tmp_path / "repo").state
    short = wire.size_of(question.request_of("m", handoff.NO_PREVIOUS, PROMPT))
    words = PROMPT + "x" * (size - short)
    assert wire.size_of(question.request_of("m", handoff.NO_PREVIOUS, words)) == size
    jev = Jev(0.9)
    worker.worked(waiting(state, words), home(tmp_path / "config"), NOW, jev.asker())
    assert len(jev.sent) == int(asked)
    (one,) = queue.lines(state / queue.QUEUE, Correction)
    assert one.p_lesson == (0.9 if asked else None)


def test_the_request_to_jev_is_the_agreed_body_and_nothing_more(tmp_path: Path) -> None:
    state = workspace(tmp_path / "repo").state
    owner = "Run the checks before you push."
    previous = "I pushed the branch to origin."
    path = waiting(state)
    correction = Correction(
        at=NOW, session="c7", cwd=str(state.parents[1]), owner=owner, previous=previous
    )
    path.write_bytes(msgspec.json.encode(correction))
    jev = Jev(0.9)
    transport = httpx.MockTransport(jev)
    asker = judge_jev_ask.Asker(
        key="a-key", url="https://jev", model="jev-model-7", transport=transport
    )
    worker.worked(path, home(tmp_path / "config"), NOW, asker)
    lesson = {
        "instructions": question.ASKED,
        "criteria": {"true": question.LESSON, "false": question.NO_LESSON},
        "type": "noul",
    }
    assert jev.sent == [
        {
            "model": "jev-model-7",
            "state": {"the agent's last message": previous, "the owner's reply": owner},
            "questions": {"lesson": lesson},
        }
    ]


def test_a_time_out_of_jev_is_one_line_of_the_log_and_queues_nothing(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path / "repo").state

    def timed_out(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("no reply in time", request=request)

    transport = httpx.MockTransport(timed_out)
    asker = judge_jev_ask.Asker(
        key="a-key", url="https://jev", model="m", transport=transport
    )
    done = worker.worked(waiting(state), home(tmp_path / "config"), NOW, asker)
    assert (done.queued, done.p_lesson) == (False, None)
    lines = [json.loads(line) for line in (state / queue.LOG).read_text().splitlines()]
    errors = [line["error"] for line in lines if "error" in line]
    assert len(errors) == 1
    assert errors[0].rpartition(": ")[2] == judge_jev_ask.NO_ANSWER.why
    assert not (state / queue.QUEUE).exists()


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
    path.write_bytes(
        handoff.correction({"session_id": "c1"}, str(older / "sub"), PROMPT)
    )
    if not team_exists:
        team.unlink()

    jev = Jev(0.99)
    done = worker.worked(path, home(tmp_path / "config"), NOW, jev.asker())
    assert done.queued is team_exists
    assert bool(jev.sent) is team_exists
    assert not path.exists()


def test_the_worker_sends_nothing_for_a_worktree_of_another_repository(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    other = tmp_path / "other"
    gitdir = other / ".git" / "worktrees" / "theirs"
    gitdir.mkdir(parents=True)
    (gitdir / "commondir").write_text("../..\n")
    (other / ".lem").mkdir()
    (other / ".lem" / "settings.toml").write_text("")
    theirs = tmp_path / "theirs"
    (theirs / ".lem").mkdir(parents=True)
    (theirs / ".lem" / "settings.toml").write_text("")
    (theirs / ".git").write_text(f"gitdir: {gitdir}\n")
    path = waiting(where.state)
    path.write_bytes(handoff.correction({"session_id": "c1"}, str(theirs), PROMPT))

    jev = Jev(0.99)
    done = worker.worked(path, home(tmp_path / "config"), NOW, jev.asker())
    assert done.queued is False
    assert jev.sent == []
    assert not (where.state / queue.QUEUE).exists()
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


def test_a_link_in_the_waiting_folder_is_refused_and_its_target_kept(
    tmp_path: Path,
) -> None:
    state = workspace(tmp_path / "repo").state
    notes = tmp_path / "notes.txt"
    notes.write_bytes(b"the owner's own notes\n")
    (state / queue.WAITING).mkdir()
    link = state / queue.WAITING / "1-1.json"
    link.symlink_to(notes)
    jev = Jev(0.9)
    with pytest.raises(Refusal) as caught:
        worker.worked(link, home(tmp_path / "config"), NOW, jev.asker())
    assert caught.value.code == "not-waiting"
    assert link.is_symlink()
    assert notes.read_bytes() == b"the owner's own notes\n"
    assert jev.sent == []


def imported(path: Path) -> tuple[set[str], set[str]]:
    """The modules a file imports by an import line, and those it imports by a call of
    `import_module` whose argument is a text."""
    tree = ast.parse(path.read_text())
    names: set[str] = set()
    by_name: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module)
        elif isinstance(node, ast.Call):
            by_name.update(named_module(node))
    return names, by_name


def named_module(call: ast.Call) -> set[str]:
    """The module a call of `import_module` names by a text; none for any other call."""
    called = call.func
    name = called.attr if isinstance(called, ast.Attribute) else ""
    if isinstance(called, ast.Name):
        name = called.id
    first = call.args[0] if call.args else None
    if name != "import_module" or not isinstance(first, ast.Constant):
        return set()
    return {first.value} if isinstance(first.value, str) else set()


def in_hooks(name: str) -> bool:
    """Whether the module `name` is `lem.hooks` or one of its modules."""
    return name == "lem.hooks" or name.startswith("lem.hooks.")


def test_the_hooks_reach_no_writer_of_lems_home(tmp_path: Path) -> None:
    walked = [imported(path) for path in HOOKS.glob("*.py")]
    names = {name for lines, _ in walked for name in lines}
    lems = {name for name in names if name.split(".")[0] == "lem"}
    assert all(in_hooks(name) for name in lems)
    assert not any(name.startswith(("lem.settings", "lem.store")) for name in lems)
    # the standard library and `lem.hooks` alone: no package outside them
    outside = {
        name
        for name in names
        if name.split(".")[0] not in sys.stdlib_module_names and not in_hooks(name)
    }
    assert outside == set()
    # a module imported by name, a selector's too, is one of `lem.hooks`
    by_name = {name for _, called in walked for name in called}
    by_name |= {module for _, module in hook_main.SELECTORS}
    assert {name for name in by_name if not in_hooks(name)} == set()
    assert tmp_path.is_dir()
