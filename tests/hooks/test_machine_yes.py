"""The correction hook's read of the machine's yes and the app's: the hook's machine tables are
the tables the app gives to the machine's file alone, and the two say yes to the same files. On
a file the hook reads as a yes and the app refuses, the worker the hook starts sends nothing and
leaves no file (`addons/corrections/worker.py`)."""

import json
import tomllib
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest

from hooks.claude_code import calls_of, hooked, stand_in, workspace
from lem.adapters import judge_jev_ask
from lem.addons.corrections import queue, worker
from lem.hooks import machine_yes
from lem.kernel import folders
from lem.kernel.errors import Refusal
from lem.settings import load, places

NOW = datetime(2026, 12, 9, 10, 0, tzinfo=UTC)
YES = "[corrections]\ncollect = true\n"
# Each machine's file, and whether both reads say yes to it.
MACHINE_FILES = {
    "yes": (YES, True),
    "no": ("[corrections]\ncollect = false\n", False),
    "empty": ("", False),
    "yes-with-a-machine-table": (f"[load]\nstart = 3\n{YES}", True),
    "unknown-table": (f"{YES}[tools]\nwebrev = true\n", False),
    "table-of-another-file": (f"{YES}[seats]\nreviewer = 'codex/a:high'\n", False),
    "unknown-key-of-corrections": (f"{YES}send = true\n", False),
    "collect-as-a-word": ("[corrections]\ncollect = 'yes'\n", False),
}


def app_says_yes(home: Path, text: str) -> bool:
    """The app's yes: the machine's file loads and says `collect = true`."""
    home.mkdir(parents=True)
    (home / places.MACHINE).write_text(text)
    try:
        return load.machine_of(home, {"HOME": str(home.parent)}).corrections.collect
    except Refusal:
        return False


def test_the_hooks_machine_tables_are_the_apps_tables_of_the_machine_alone() -> None:
    alone = {
        table for table, scopes in places.TABLES if scopes == (places.Scope.machine,)
    }
    assert alone == machine_yes.MACHINE_TABLES


@pytest.mark.parametrize(
    ("text", "yes"), MACHINE_FILES.values(), ids=MACHINE_FILES.keys()
)
def test_the_hook_and_the_app_say_yes_to_the_same_machine_files(
    tmp_path: Path, text: str, *, yes: bool
) -> None:
    hook_says = machine_yes.said_yes(tomllib.loads(text))
    assert (hook_says, app_says_yes(tmp_path / "lem", text)) == (yes, yes)


def test_a_yes_of_the_hook_that_the_app_refuses_sends_nothing_and_leaves_no_file(
    tmp_path: Path,
) -> None:
    config = tmp_path / "config"
    home = config / "lem"
    home.mkdir(parents=True)
    (home / folders.MARKER).write_bytes(folders.FORM)
    gap = f"{YES}[load]\nstart = -1\n"
    (home / places.MACHINE).write_text(gap)
    assert machine_yes.said_yes(tomllib.loads(gap))
    hook, calls = stand_in(tmp_path / "app")
    workspace(tmp_path / "repo")
    event = {
        "hook_event_name": "UserPromptSubmit",
        "prompt": "never push without asking",
        "cwd": str(tmp_path / "repo"),
        "session_id": "c1",
        "transcript_path": "",
    }
    ran = hooked(
        "corrections",
        json.dumps(event).encode(),
        LEM_HOOK_BIN=str(hook),
        XDG_CONFIG_HOME=str(config),
    )
    assert ran.returncode == 0
    (call,) = [line for line in calls_of(calls, 1) if line[:1].isalpha()]
    written = Path(call.rpartition(" ")[2])
    sent: list[httpx.Request] = []

    def jev(request: httpx.Request) -> httpx.Response:
        sent.append(request)
        return httpx.Response(500)

    asker = judge_jev_ask.Asker(
        key="a-key", url="https://jev", model="m", transport=httpx.MockTransport(jev)
    )
    environ = {"XDG_CONFIG_HOME": str(config), "HOME": str(tmp_path)}
    done = worker.worked(written, environ, NOW, asker)
    assert done == worker.Worked(
        queued=False, p_lesson=None, why="the machine says no to the queue"
    )
    assert sent == []
    assert list(written.parent.iterdir()) == []
    assert written.parent.name == queue.WAITING
