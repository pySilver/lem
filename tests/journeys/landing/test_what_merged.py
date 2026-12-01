"""The list of what merged on a real repository and `LocalForge` (criterion 6): each reply of the
merge agent goes into a review file of its own before its read goes on record, and a careful
change the merge agent merged waits for nothing in `lem waiting` or on the board, and shows the
review its merge followed on its Overview, before and after the owner's Seen. The world is
`tests/journeys/test_skeleton.py`'s.

The skeleton's task is not careful, and a careful task of the fast track is not green: the
careful case marks the proposal careful on the record before the merge agent's read, as a
careful request of the standard track would carry it, and the rest runs the real commands."""

from typing import TYPE_CHECKING
from zoneinfo import ZoneInfo

from msgspec.structs import replace

from journeys.landing.test_merge import answered, due, landed, landing, read
from journeys.test_skeleton import MERGE, SLUG, brief, command, made, upto
from lem.app.owner import listing
from lem.board.inputs.layout import Viewer
from lem.board.views.ask import Ask
from lem.board.views.gather import gather
from lem.board.views.panel import merged
from lem.board.views.waits.view import waits
from lem.board.views.world import Clock, Place
from lem.kernel import clock
from lem.records.landing.record import Landing
from lem.store import places, tasks

if TYPE_CHECKING:
    from datetime import datetime
    from pathlib import Path

    import pytest

    from journeys.landing.test_merge import Capsys
    from journeys.test_skeleton import World
    from lem.board.inputs.task.cards import Review
    from lem.board.views.world import World as Board
    from lem.records.record import Record
    from lem.store.tasks import Change

RIGHT = (
    "Verdict: merge.\n\nThe change is right. One note: the README has no other typo.\n"
)
SEEN = command("task", "seen", "SLUG")


def test_the_reply_goes_into_its_own_file_before_its_read_goes_on_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge-review")
    assert brief(capsys, world)["ok"]
    update = tasks.update

    def stopped(state: Path, slug: str, change: Change, expect: int) -> Record:
        before = tasks.read(state, slug).landing or Landing()
        if len((change(tasks.read(state, slug)).landing or Landing()).reads) > len(
            before.reads
        ):
            raise KeyboardInterrupt
        return update(state, slug, change, expect)

    monkeypatch.setattr(tasks, "update", stopped)
    try:
        answered(capsys, world, RIGHT)
    except KeyboardInterrupt:
        capsys.readouterr()
    monkeypatch.setattr(tasks, "update", update)
    kept = sorted(path.name for path in world.task_folder.glob("merge-review-*.md"))
    assert len(kept) == 1
    assert (world.task_folder / kept[0]).read_text() == RIGHT
    assert "reads" not in landing(world)
    assert not (world.task_folder / "merge-review.md").exists()
    assert due(capsys, world)["step"] == "merge-review"

    again = answered(capsys, world, RIGHT)
    assert again["ok"], again
    (written,) = landing(world)["reads"]
    assert written["review"] == kept[0]
    assert (world.task_folder / "merge-review.md").read_text() == RIGHT


def test_a_careful_merge_of_the_merge_agent_waits_for_nothing_and_shows_its_review(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Capsys
) -> None:
    world = made(tmp_path, monkeypatch)
    settings = world.checkout / ".lem" / "settings.toml"
    settings.write_text(
        settings.read_text().replace(
            'land = "agent"', 'land = "agent"\ncareful = "agent"'
        )
    )
    upto(capsys, world, "merge-review")
    state = places.state_of(world.checkout)
    record = tasks.read(state, SLUG)

    def careful(found: Record) -> Record:
        shown = found.landing or Landing()
        proposed = shown.proposed
        assert proposed is not None
        return replace(
            found, landing=replace(shown, proposed=replace(proposed, careful=True))
        )

    tasks.update(state, SLUG, careful, record.revision)
    said = read(capsys, world, RIGHT)
    assert said["ok"], said
    assert MERGE(capsys, world)["ok"]
    landed(capsys, world)
    review = landing(world)["reads"][-1]["review"]

    now = clock.now()
    listed = listing.listed(world.checkout, None, now, now.date())
    assert (listed.pull_requests, listed.count) == ((), 0)
    board = board_of(world, now)
    assert waits(board).stacks == ()
    card = review_of(board)
    assert card.text.text == RIGHT
    assert card.artifact.label == review

    assert SEEN(capsys, world)["ok"]
    assert (tasks.read(state, SLUG).landing or Landing()).seen is not None
    after = board_of(world, now)
    assert waits(after).stacks == ()
    assert review_of(after) == card


def board_of(world: World, now: datetime) -> Board:
    """The board's world of the workspace, for the task's Overview over Waits for you."""
    viewer = Viewer(
        host="mac",
        workspace="repo",
        base="/mac/repo",
        local=True,
        task=SLUG,
        tab="overview",
        view="waits",
    )
    ask = Ask(
        viewer=viewer,
        clock=Clock(now=now, zone=ZoneInfo("UTC")),
        version="v",
        place=Place(repo="repo", base="main", path=str(world.checkout)),
        home=world.folder / "home",
    )
    return gather(world.checkout, ask)


def review_of(board: Board) -> Review:
    """The merge review on the task's Overview."""
    shown = next(one for one in board.tasks if one.record.task.slug == SLUG)
    card = merged.review(board, shown)
    assert card is not None
    return card
