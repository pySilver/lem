"""The block `no checks` of `lem land start`, whose one place is the board's server's message in
the owner's Inbox: the refusal says the block's one line, as every block of the owner's does,
with what the task waits for, the key to set with one example, the board's address of the task's
thread and "or type your answer here" (`model/owner/inbox_line.py`). A journey on a real
repository, as `test_base.py` runs the rest of that path."""

from typing import TYPE_CHECKING

from fakes.served import served
from journeys.landing.test_base import START, refused
from journeys.test_skeleton import SETTINGS, SLUG, made, upto

if TYPE_CHECKING:
    from pathlib import Path

    import pytest


def test_the_block_of_no_checks_says_its_one_line_with_the_threads_link(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "start")
    settings = world.checkout / ".lem" / "settings.toml"
    settings.write_bytes(SETTINGS.split(b"[checks]")[0])
    board = served(world.checkout)
    blocked = START(capsys, world)
    refused(blocked, "no-checks")
    assert blocked["say"] == (
        f"{SLUG} waits for a check command: set checks.commands in .lem/settings.toml, "
        'for example commands = ["make test"]. Answer in the Inbox '
        f"({board}/inbox/{SLUG}), or type your answer here."
    )
    again = START(capsys, world)
    refused(again, "no-checks")
    assert again["say"] == blocked["say"]
