"""The mailbox row of `lem doctor` names a missing `StopFailure` waiter with the block to add,
and reads the owner's Claude Code settings without writing them.

A turn that ended on an API error runs Claude Code's `StopFailure` hooks instead of its `Stop`
hooks, so a pane that waits for the plan limit wakes only with that entry (the task
plan-limit-waits-and-wakes-in-place, its probe of 2026-12-11 on Claude Code 2.1.345).

A planner or a reviewer on Claude Code beside a task's session on Codex gets a row of that waiter
of its own, required unless a fallback on another agent whose program is on the PATH covers each
of them (criteria 1 and 2 of the plan
`2026-12-13-doctor-checks-the-mailbox-hook-for-claude-seats-that-get-mail`). Those cases name the
row in their own words, so that they start on the base and fail there on the row it lacks.
"""

from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.cli.doctor.mailbox import mailbox_row
from lem.cli.doctor.row import failing
from lem.cli.doctor.rows import gathered
from unit.settings.doctor.stage import Stage, named
from unit.settings.doctor.test_codex_seats import (
    INIT_CODEX_SEAT,
    codex_on,
    hooks,
    looking,
    seated,
)

if TYPE_CHECKING:
    from pathlib import Path

# The events of the mailbox waiter before the plan limit's wake: no `StopFailure`.
WITHOUT_STOP_FAILURE = ("SessionStart", "Stop", "UserPromptSubmit")
# The row of the Claude Code mailbox waiter beside a task's session on Codex.
HOOK_ROW = "Claude Code mailbox hook"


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


def test_a_codex_session_requires_the_mailbox_hook_of_its_claude_planner_and_reviewer(
    tmp_path: Path,
) -> None:
    stage = Stage(tmp_path)
    stage.tool("mailbox-chat.py")
    codex_on(stage, [])
    checkout = seated(stage, {"session": INIT_CODEX_SEAT})
    settings = stage.mailbox_settings(events=WITHOUT_STOP_FAILURE)
    before = settings.read_bytes()
    look = looking(stage, checkout, hooks())
    row = named(gathered(look), HOOK_ROW)
    assert (row.need, row.found) == ("required", False), row
    detail = compact(row.detail or "")
    assert '"StopFailure":[' in detail, row
    assert '"command":"mailbox-chat.pyclaude-hook"' in detail, row
    said = (row.without_it or "").lower()
    assert "planner" in said, row
    assert "reviewer" in said, row
    assert settings.read_bytes() == before
    stage.mailbox_settings()
    assert named(gathered(look), HOOK_ROW).found is True


@pytest.mark.parametrize(
    ("fallback", "need"),
    [(INIT_CODEX_SEAT, "recommended"), ("claude/opus:high", "required")],
)
def test_only_a_fallback_on_codex_makes_the_claude_mailbox_hook_recommended(
    tmp_path: Path, *, fallback: str, need: str
) -> None:
    stage = Stage(tmp_path)
    stage.tool("mailbox-chat.py")
    codex_on(stage, [])
    checkout = seated(stage, {"session": INIT_CODEX_SEAT, "fallback": fallback})
    stage.mailbox_settings(events=WITHOUT_STOP_FAILURE)
    rows = gathered(looking(stage, checkout, hooks()))
    row = named(rows, HOOK_ROW)
    assert (row.need, row.found) == (need, False), row
    fails = HOOK_ROW in {failed.name for failed in failing(rows)}
    assert fails is (need == "required")
    names_codex = "Codex" in (row.without_it or "")
    assert names_codex is (need == "recommended"), row
