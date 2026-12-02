"""The moment of the owner's last message (`hooks/heard.py`): the prompt hook touches `heard` in a
home folder of this Lem on a prompt of his, in every repository and whether or not the machine
says yes to the correction queue; on the text of an agent's machinery, the launch line of a
task's session, and a prompt of a session nobody attends, it touches nothing. The forms of the
prompts are samples written for this test, in the forms the transcripts of Claude Code 2.1.332
and 2.1.333 showed on 2026-12-02 (`origin.kind` `human`, `plugin`, `peer`, `task-notification`)."""

import json
import os
from typing import TYPE_CHECKING

import pytest

from hooks.claude_code import hooked
from lem.hooks import heard
from lem.kernel import folders

if TYPE_CHECKING:
    from pathlib import Path

HIS = (
    "keep the dash in the export",
    "y",
    '<pasted_content id="ab12">\nthe log\n</pasted_content id="ab12">',
    "The plannotator plugin sent a message: Plannotator Inbox: Answers to your questions",
    "/lem drop keep-a-dash",
)
NOT_HIS = (
    "",
    "   ",
    "<task-notification>\n<task-id>b1</task-id>\n<status>completed</status>",
    "Another Claude session sent a message: the builder's report",
    "Read /Users/x/.lem/state/tasks/keep-a-dash/brief-3.md and follow it.",
    "<system-reminder>a reminder</system-reminder>",
    "<local-command-stdout>done</local-command-stdout>",
    "[peer chat] from the right pane",
    "This session is being continued from a previous conversation",
    "Stop hook feedback: lem: keep-a-dash inbox",
)


@pytest.mark.parametrize("prompt", HIS)
def test_a_prompt_of_his_counts(prompt: str) -> None:
    assert heard.his(prompt)


@pytest.mark.parametrize("prompt", NOT_HIS)
def test_text_of_the_machinery_does_not_count(prompt: str) -> None:
    assert not heard.his(prompt)


def home_of_lem(folder: Path) -> Path:
    """A home folder of this Lem, whose machine says no to the correction queue."""
    home = folder / "lem"
    home.mkdir(parents=True)
    (home / folders.MARKER).write_bytes(folders.FORM)
    (home / "machine.toml").write_text("")
    return home


def submitted(prompt: str, cwd: Path) -> bytes:
    """A UserPromptSubmit event of `prompt`."""
    event = {
        "hook_event_name": "UserPromptSubmit",
        "prompt": prompt,
        "session_id": "c1",
        "cwd": str(cwd),
    }
    return json.dumps(event).encode()


def test_the_hook_touches_heard_on_his_prompt_and_on_nothing_else(
    tmp_path: Path,
) -> None:
    home = home_of_lem(tmp_path / "config")
    stamp = home / heard.NAME
    config = str(tmp_path / "config")
    for prompt in NOT_HIS:
        hooked("corrections", submitted(prompt, tmp_path), XDG_CONFIG_HOME=config)
    assert not stamp.exists()
    asleep = submitted(HIS[0], tmp_path)
    hooked(
        "corrections", asleep, XDG_CONFIG_HOME=config, CLAUDE_CODE_SESSION_ATTENDED="0"
    )
    assert not stamp.exists()
    ran = hooked(
        "corrections",
        submitted(HIS[0], tmp_path),
        XDG_CONFIG_HOME=config,
        CLAUDE_CODE_SESSION_ATTENDED="1",
    )
    assert (ran.returncode, ran.stdout, ran.stderr) == (0, b"", b"")
    assert stamp.read_bytes() == b""
    # an old moment is moved to the moment of the next prompt of his
    os.utime(stamp, (1_000_000, 1_000_000))
    hooked(
        "corrections",
        submitted(HIS[1], tmp_path),
        XDG_CONFIG_HOME=config,
        CLAUDE_CODE_SESSION_ATTENDED="1",
    )
    assert stamp.stat().st_mtime > 1_000_000


def test_a_home_folder_this_lem_did_not_make_gets_no_stamp(tmp_path: Path) -> None:
    other = tmp_path / "config" / "lem"
    other.mkdir(parents=True)
    hooked(
        "corrections",
        submitted(HIS[0], tmp_path),
        XDG_CONFIG_HOME=str(tmp_path / "config"),
        CLAUDE_CODE_SESSION_ATTENDED="1",
    )
    assert not (other / heard.NAME).exists()
