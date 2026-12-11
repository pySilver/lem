"""The hooks' entry and its event, called in this process: `raw.event` reads one whole JSON object
from a pipe that stays open and gives up at its deadline, `main.main` exits 0 and says nothing
when a hook fails or the app's own files are not whole, and `serve.answer` asks with the
environment it was given whether the board server starts.

The event comes on an OS pipe, which is what Claude Code writes to; the real `hooks/run` is
tests/hooks/test_manifest.py's.
"""

import os
import sys
import threading
from typing import TYPE_CHECKING

import pytest

from lem.hooks import main, raw, serve, stop, versions

if TYPE_CHECKING:
    from pathlib import Path

# The bound of a join, which only turns a read that hangs into a red: no case asserts a time.
JOINED = 10.0
SAID = "the hook's words"


class Exited(Exception):
    """`os._exit`, stood in: the code the entry exited with."""

    def __init__(self, code: int) -> None:
        super().__init__(code)
        self.code = code


def exited(code: int) -> None:
    """Stop the entry where `os._exit` would end its process."""
    raise Exited(code)


def entered(monkeypatch: pytest.MonkeyPatch, selector: str) -> int:
    """Run `lem-hook SELECTOR` in this process; the code it exited with."""
    monkeypatch.setattr(sys, "argv", ["lem-hook", selector])
    monkeypatch.setattr(os, "_exit", exited)
    with pytest.raises(Exited) as stopped:
        main.main()
    return stopped.value.code


def failed(environ: object, behind: object) -> str:
    """A hook's answer that fails as a hook's work can."""
    raise ValueError("the hook could not do its work")


def said(environ: object, behind: object) -> str:
    """A hook's answer that prints, whatever it is given."""
    return SAID


def no_app() -> str | None:
    """`versions.app_root` of an app whose own files are not whole."""
    return None


@pytest.mark.parametrize(
    ("written", "found"),
    [
        pytest.param(
            b'{"prompt": "fix the login"}', {"prompt": "fix the login"}, id="whole"
        ),
        pytest.param(b'{"prompt": "fix', {}, id="half"),
    ],
)
def test_the_event_is_its_first_whole_object_and_no_event_at_the_deadline(
    monkeypatch: pytest.MonkeyPatch, written: bytes, found: dict[str, str]
) -> None:
    reader, writer = os.pipe()
    monkeypatch.setattr(raw, "WAIT", 0.2)
    read: list[raw.Event] = []
    with os.fdopen(reader, "rb") as stdin, os.fdopen(writer, "wb") as pipe:
        monkeypatch.setattr(sys, "stdin", stdin)
        pipe.write(written)
        pipe.flush()
        # the write end stays open: Claude Code may never close it
        thread = threading.Thread(target=lambda: read.append(raw.event()), daemon=True)
        thread.start()
        thread.join(JOINED)
        alive = thread.is_alive()
    assert not alive
    assert read == [found]


def test_a_hook_that_fails_and_an_app_that_is_not_whole_say_nothing_and_exit_0(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("CLAUDE_PLUGIN_ROOT", raising=False)
    whole = versions.app_root
    monkeypatch.setattr(stop, "answer", said)
    # the stand-in hook prints while the app is whole
    assert entered(monkeypatch, "stop") == 0
    assert capsys.readouterr().out == SAID
    monkeypatch.setattr(versions, "app_root", no_app)
    assert entered(monkeypatch, "stop") == 0
    assert capsys.readouterr().out == ""
    monkeypatch.setattr(versions, "app_root", whole)
    monkeypatch.setattr(stop, "answer", failed)
    assert entered(monkeypatch, "stop") == 0
    assert capsys.readouterr() == ("", "")


def test_a_selector_lem_has_not_says_nothing() -> None:
    assert main.run("unknown", {}) == ""


def test_the_server_starts_by_the_environment_the_hook_was_given(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)
    (repo / ".lem").mkdir()
    (repo / ".lem" / "settings.toml").write_text("")
    monkeypatch.setattr(raw, "event", lambda: {"cwd": str(repo)})
    starts: list[tuple[str, str, str | None]] = []
    monkeypatch.setattr(serve, "start", lambda *call: starts.append(call))
    home = {"XDG_CONFIG_HOME": str(tmp_path / "config")}
    assert serve.answer({**home, "LEM_SERVE": "off"}, None) == ""
    assert starts == []
    assert serve.answer(home, None) == ""
    assert [checkout for _, checkout, _ in starts] == [str(repo.resolve())]
