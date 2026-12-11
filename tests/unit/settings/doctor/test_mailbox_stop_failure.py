"""The mailbox row of `lem doctor` names a missing `StopFailure` waiter with the block to add,
and reads the owner's Claude Code settings without writing them.

A turn that ended on an API error runs Claude Code's `StopFailure` hooks instead of its `Stop`
hooks, so a pane that waits for the plan limit wakes only with that entry (the task
plan-limit-waits-and-wakes-in-place, its probe of 2026-12-11 on Claude Code 2.1.345).
"""

from typing import TYPE_CHECKING

import msgspec

from lem.cli.doctor.mailbox import mailbox_row
from unit.settings.doctor.stage import Stage

if TYPE_CHECKING:
    from pathlib import Path

# The events of the mailbox waiter before the plan limit's wake: no `StopFailure`.
WITHOUT_STOP_FAILURE = ("SessionStart", "Stop", "UserPromptSubmit")


def compact(text: str) -> str:
    """The text with no white space, so a block reads the same in any layout."""
    return "".join(text.split())


def test_a_waiter_missing_on_stop_failure_is_named_with_its_block_and_the_file_unchanged(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    stage.tool("mailbox-chat.py")
    settings = stage.mailbox_settings(events=WITHOUT_STOP_FAILURE)
    before = settings.read_bytes()
    row = mailbox_row(stage.look())
    assert row.found is False, row
    assert "StopFailure" in (row.detail or ""), row
    texts = [
        compact(value)
        for value in msgspec.structs.asdict(row).values()
        if isinstance(value, str)
    ]
    blocks = [text for text in texts if '"StopFailure":[' in text]
    assert blocks, row
    block = blocks[0]
    assert '"command":"mailbox-chat.pyclaude-hook"' in block, row
    assert '"asyncRewake":true' in block, row
    assert settings.read_bytes() == before
