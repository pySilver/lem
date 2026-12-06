"""A block of a seat no fallback could take, whose one place is the board's server's message in
the owner's Inbox (criterion 4 of `docs/plans/2026-12-05-one-question-one-place.md`, task 3):
`lem seat failed` says the one line the session shows when it writes the block, with the
board's address of the task's thread; a stand-in, which blocks nothing, says no such line."""

from typing import TYPE_CHECKING

from fakes.command import lem
from fakes.served import served
from unit.sessions.world import SLUG, here_of, made

if TYPE_CHECKING:
    from pathlib import Path

    from fakes.command import Ran
    from lem.app.sessions.here import Here

FAILED = ("--seat", "codex/gpt-6.2-sol:high", "--error", "login")


def failed(here: Here) -> Ran:
    """`lem seat failed` of the reviewer's seat, which is not logged in."""
    return lem("seat", "failed", SLUG, "reviewer", *FAILED, cwd=here.where.checkout)


def test_criterion_4_a_block_says_its_one_line_with_the_threads_link(
    tmp_path: Path,
) -> None:
    here = here_of(tmp_path)
    made(here, status="building", lead="builder")
    (here.where.lem / "settings.toml").write_text("[seats]\nfallback = false\n")
    board = served(here.where.checkout)
    ran = failed(here)
    assert ran.code == 0, ran
    assert ran.envelope()["say"] == (
        "Blocked: the reviewer's seat `codex/gpt-6.2-sol:high` gave an error: it is not "
        "logged in, and no fallback may stand in for it. Answer in the Inbox "
        f"({board}/inbox/{SLUG}), or type your answer here."
    )


def test_a_stand_in_says_no_line_of_the_inbox(tmp_path: Path) -> None:
    here = here_of(tmp_path)
    made(here, status="building", lead="builder")
    ran = failed(here)
    assert ran.code == 0, ran
    assert "say" not in ran.envelope()
