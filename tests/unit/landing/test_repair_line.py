"""The block after two repairs that failed, whose one place is the board's server's message in the
owner's Inbox (criterion 4 of `docs/plans/2026-12-05-one-question-one-place.md`, task 3): `lem
land checks --repair-limit` says the one line the session shows, with the board's address of
the task's thread."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import checks_repair
from lem.store import tasks
from unit.landing.worlds import CHECKED, task
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

SLUG = "fix-the-login"
LINK = f"http://127.0.0.1:4537/studio/repo/inbox/{SLUG}"


def test_criterion_4_the_repair_block_says_its_one_line_with_the_threads_link(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path / "repo")
    tasks.create(where.state, task(checked=replace(CHECKED, outcome="red")))
    said = checks_repair.run(where.checkout, SLUG, LINK)
    assert said.say == (
        f"The landing of {SLUG} waits for the owner: two builders could not repair the "
        f"checks. Answer in the Inbox ({LINK}), or type your answer here."
    )
