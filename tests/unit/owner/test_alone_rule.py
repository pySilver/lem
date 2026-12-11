"""The one rule of whether a task goes alone now, read from the task's own word
(`docs/plans/2026-12-05-go-alone-and-the-count-of-waits.md`, "How it works", its second chart;
criteria 6 and 8; `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 3), the night's path that his first word on a night's task
ends (`docs/plans/2026-12-05-go-alone-review-fixes.md`, criterion 1) and that a go-on of this
release keeps (`docs/plans/2026-12-05-go-alone-second-review-fixes.md`, criterion 1), and the
record forms its words keep: a record of Lem 0.4.23 or 0.4.24 reads, and what the new code writes
keeps each of its keys."""

from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import record
from lem.app.asks import put, recorded
from lem.app.tasks import goes_on, opening
from lem.kernel import folders
from lem.kernel.errors import Refusal
from lem.model.decisions import marks
from lem.model.landing import merge
from lem.model.owner import alone as rule
from lem.model.task import merge_mark, release, resumes
from lem.records.asks import Ask, Question
from lem.records.base import Frozen
from lem.records.decisions import Taken
from lem.records.holds import OwnerHold
from lem.records.journal.entry import Entry
from lem.records.landing.record import Landing
from lem.records.record import Record
from lem.records.task import Shape, Task
from lem.records.tickets import Ticket
from lem.store import places, tasks
from unit.asks import world as asks
from unit.owner import alone_world
from unit.task.spaces import result, workspace

if TYPE_CHECKING:
    from pathlib import Path

EIGHT = datetime(2026, 12, 5, 8, 0, tzinfo=UTC)
MINE = Shape(type="feat", why="his words", track="full")
THEIRS = replace(MINE, someone_else=True)
NIGHT = date(2026, 12, 5)
# Criterion 1 of the review fixes: the night opens tidy-export-names at 02:00, his "with me" at
# 08:00, his "go alone" at 09:00, on a day before the clock's, so that what a case writes now
# comes after each.
TIDY = "tidy-export-names"
NIGHT_OPEN = datetime(2026, 12, 4, 2, 0, tzinfo=UTC)
WITH_ME = NIGHT_OPEN + timedelta(hours=6)
GO_ALONE = NIGHT_OPEN + timedelta(hours=7)
# Criterion 1 of the second fixes: its breaker trips at 11:00, and it goes on in
# tidy-export-names-2, which still names the release before this one, which it began on.
BREAKER_AT = NIGHT_OPEN + timedelta(hours=9)
GONE_ON = "tidy-export-names-2"
# The release before this one, from the place a release moves it, so that a release leaves
# these cases green.
BEFORE = release.BEFORE
CELL = "Keep an empty cell for a missing name?"
NEXT_QUESTION = f"""# The names of the export

:::question
{CELL}

- [ ] Yes
- [ ] No

Recommended: Yes
:::
"""


def task(**fields: object) -> Task:
    return record("export-notes-in-order", **fields).task


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        ({}, rule.Alone(alone=False)),
        ({"shape": THEIRS}, rule.Alone(alone=False)),
        ({"ticket": Ticket(tracker="github", id="44")}, rule.Alone(alone=False)),
        (
            {"mode": "alone", "mode_since": EIGHT, "shape": THEIRS, "plan_only": True},
            rule.Alone(alone=True, by="word", plan_only=True),
        ),
        ({"mode": "alone", "mode_since": EIGHT}, rule.Alone(alone=True, by="word")),
        (
            {"mode": "alone", "mode_since": EIGHT, "opened": EIGHT, "night": NIGHT},
            rule.Alone(alone=True, by="night"),
        ),
        ({"mode": "alone", "night": NIGHT}, rule.Alone(alone=True, by="night")),
        (
            {
                "mode": "alone",
                "mode_since": EIGHT + timedelta(hours=1),
                "opened": EIGHT,
                "night": NIGHT,
            },
            rule.Alone(alone=True, by="word"),
        ),
        (
            {
                "mode": "with-owner",
                "mode_since": EIGHT + timedelta(hours=1),
                "opened": EIGHT,
                "night": NIGHT,
            },
            rule.Alone(alone=False),
        ),
        (
            {"mode": "with-owner", "mode_since": EIGHT - timedelta(days=1)},
            rule.Alone(alone=False),
        ),
    ],
    ids=[
        "no word asks him",
        "a request somebody else wrote asks him",
        "a ticket with no shape yet asks him",
        "his go alone stands with its stop at the plan",
        "his go alone of lem 0.4.26 stays alone",
        "a night's task with no word since its open takes the night's path",
        "a night's task of a record with no moment takes the night's path",
        "his go alone on a night's task sends it alone by his word",
        "his with me on a night's task asks him",
        "his with me of yesterday asks him",
    ],
)
def test_whether_a_task_goes_alone_now(
    fields: dict[str, object], expected: rule.Alone
) -> None:
    assert rule.alone(task(**fields)) == expected


def nights_task(checkout: Path) -> Record:
    """Criterion 1, step 1: the night opens tidy-export-names at 02:00, as the `lem task open
    --night` of Lem 0.4.26 wrote it, with no `autonomous`, so that his words of that release
    still reach it, in its interview."""
    asked = opening.Asked(
        slug=TIDY, ask="tidy the names of the export", night="2026-12-04"
    )
    made = opening.fresh(places.workspace(checkout), asked, None, NIGHT_OPEN)
    made = replace(made, task=replace(made.task, autonomous=False))
    hold = OwnerHold(
        on="interview", line="the interview waits for the owner", since=NIGHT_OPEN
    )
    opened = replace(made, task=replace(made.task, hold=hold))
    return tasks.create(checkout / places.STATE, opened)


def put_refused(world: alone_world.World, slug: str) -> None:
    """The session's `lem ask put` of `NEXT_QUESTION` in the task `slug` is refused, and
    nothing is sent or written: no ask, and no option taken for the owner."""
    sent = len(world.inbox.messages)
    path = asks.ask_file(world.checkout.parent / "session", NEXT_QUESTION)
    asked = recorded.Asked(path=path, claude=asks.SESSION)
    with pytest.raises(Refusal) as caught:
        put.put(world.checkout, slug, asked, world.inbox)
    assert caught.value.code == "autonomous"
    assert len(world.inbox.messages) == sent
    after = world.read(slug).task
    assert after.asks == ()
    picks = [
        one
        for one in after.decisions
        if isinstance(one, Taken) and one.what != marks.REVIEW
    ]
    assert picks == []


def test_his_go_alone_after_his_with_me_on_a_nights_task_asks_him_nothing_more(
    tmp_path: Path,
) -> None:
    world = alone_world.world_of(tmp_path / "shop")
    opened = nights_task(world.checkout).task
    assert rule.alone(opened) == rule.Alone(alone=True, by="night")
    assert rule.unasked(opened) is not None
    world.worded("with-me", WITH_ME, TIDY)
    assert rule.alone(world.read(TIDY).task) == rule.Alone(alone=False)
    world.worded("alone", GO_ALONE, TIDY)
    sent_alone = world.read(TIDY).task
    assert rule.alone(sent_alone) == rule.Alone(alone=True, by="word")
    put_refused(world, TIDY)


def test_a_nights_task_with_no_word_of_his_keeps_the_nights_path_and_asks_nothing(
    tmp_path: Path,
) -> None:
    """A night's task asks the owner nothing either (decision 40 of
    `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`)."""
    world = alone_world.world_of(tmp_path / "shop")
    nights_task(world.checkout)
    put_refused(world, TIDY)
    assert rule.alone(world.read(TIDY).task) == rule.Alone(alone=True, by="night")


def test_a_nights_task_that_goes_on_after_its_breaker_keeps_whose_word_it_is() -> None:
    opened = task(night=NIGHT, opened=EIGHT, mode="alone", mode_since=EIGHT)
    later = EIGHT + timedelta(hours=3)
    went_on = resumes.breaker_task(opened, "export-notes-in-order-2", 1, later)
    assert rule.alone(went_on) == rule.Alone(alone=True, by="night")
    said = replace(opened, mode_since=EIGHT + timedelta(hours=1))
    went_on = resumes.breaker_task(said, "export-notes-in-order-2", 1, later)
    assert rule.alone(went_on) == rule.Alone(alone=True, by="word")


def test_a_nights_go_on_that_lem_0_4_24_wrote_keeps_the_nights_path(
    tmp_path: Path,
) -> None:
    went_on_at = NIGHT_OPEN + timedelta(hours=9)
    old = record(
        "tidy-export-names-2",
        opened=went_on_at,
        night=NIGHT,
        mode="alone",
        mode_since=NIGHT_OPEN,
        resumed_from=TIDY,
    )
    state = tmp_path / places.STATE
    tasks.create(state, replace(old, release="0.4.24"))
    read = tasks.read(state, "tidy-export-names-2").task
    assert rule.alone(read) == rule.Alone(alone=True, by="night")
    assert rule.unasked(read) is not None
    said = replace(old.task, slug="tidy-export-names-3", mode_since=WITH_ME)
    tasks.create(state, replace(old, release="0.4.25", task=said))
    newer = tasks.read(state, "tidy-export-names-3").task
    assert rule.alone(newer) == rule.Alone(alone=True, by="word")


def gone_on(world: alone_world.World) -> Record:
    """Criterion 1 of the second fixes, steps 1 to 4: the night opens tidy-export-names on the
    release before this one, the owner's "go alone" at 09:00 on this release, and its breaker at
    11:00, after which this release's go-on writes tidy-export-names-2 on the release before."""
    nights_task(world.checkout)
    world.worded("alone", GO_ALONE, TIDY)
    began = replace(world.read(TIDY), release=BEFORE)
    went = resumes.breaker_task(began.task, GONE_ON, 1, BREAKER_AT)
    state = world.checkout / places.STATE
    tasks.create(state, goes_on.carried_record(began, went))
    return tasks.read(state, GONE_ON)


def test_his_go_alone_holds_in_a_go_on_of_this_release_of_a_task_the_release_before_began(
    tmp_path: Path,
) -> None:
    world = alone_world.world_of(tmp_path / "shop")
    read = gone_on(world)
    assert (read.release, read.task.mode_since) == (BEFORE, GO_ALONE)
    assert rule.alone(read.task) == rule.Alone(alone=True, by="word")
    put_refused(world, GONE_ON)


class RecordOfBefore(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """The task record as Lem 0.4.24 reads it, with no `went_on`."""

    schema: int
    release: str
    revision: int = 0
    task: Task
    landing: Landing | None = None
    journal: tuple[Entry, ...] = ()


def test_a_go_on_with_its_mark_reads_in_lem_0_4_24_and_a_record_with_none_reads(
    tmp_path: Path,
) -> None:
    world = alone_world.world_of(tmp_path / "shop")
    path = places.task_folder(world.checkout / places.STATE, GONE_ON) / "task.json"
    written = gone_on(world)
    assert isinstance(written.went_on, str)
    body = path.read_bytes()
    keys = set(msgspec.json.decode(body))
    assert set(RecordOfBefore.__struct_fields__) | {"went_on"} == keys
    old = msgspec.json.decode(body, type=RecordOfBefore)
    assert (old.release, old.task, old.journal) == (
        BEFORE,
        written.task,
        written.journal,
    )
    old_form = msgspec.json.encode(old)
    assert msgspec.json.decode(old_form, type=Record).went_on is msgspec.UNSET
    assert msgspec.json.encode(msgspec.json.decode(old_form, type=Record)) == old_form


OLD_ASK = {
    "id": "q1-20261205T080000Z",
    "kind": "line",
    "path": "ask/q1-20261205T080000Z/question.md",
    "digest": "d",
    "title": "The empty cell",
    "thread": "export-notes-in-order",
    "idempotency_key": "lem-export-notes-in-order-q1-20261205T080000Z",
    "asked": "2026-12-05T08:00:00Z",
    "questions": [
        {
            "number": 1,
            "block": "question",
            "prompt": "Keep an empty cell for a missing note?",
            "options": ["Yes", "No"],
            "recommended": "Yes",
            "state": "open",
        }
    ],
}


def test_an_ask_of_lem_0_4_23_reads_and_a_new_one_keeps_each_of_its_keys() -> None:
    old = msgspec.json.decode(msgspec.json.encode(OLD_ASK), type=Ask)
    assert old.held_withdrawal is None
    assert old.questions[0].went_alone is False
    question = replace(old.questions[0], state="withdrawn", went_alone=True)
    written = msgspec.to_builtins(replace(old, questions=(question,)))
    assert set(OLD_ASK) <= set(written)
    assert set(OLD_ASK["questions"][0]) <= set(written["questions"][0])
    assert msgspec.convert(written["questions"][0], Question).went_alone


def test_the_word_of_a_task_is_kept_in_the_keys_lem_0_4_23_reads() -> None:
    said = replace(task(), mode="alone", mode_since=EIGHT, plan_only=True)
    written = msgspec.to_builtins(said)
    assert (written["mode"], written["mode_since"], written["plan_only"]) == (
        "alone",
        "2026-12-05T08:00:00Z",
        True,
    )


def test_a_task_that_ran_only_under_busy_of_lem_0_4_26_goes_on_with_him_and_his_merge(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Criterion 6 of `docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`: the
    "busy" of Lem 0.4.26 wrote no word on the task, only the owner's merge mark; read now, the
    task runs with him, takes no option for him, and its merge stays his."""
    config = tmp_path / "config"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))
    home = config / "lem"
    folders.home_marked(home)
    busy = {"word": "busy", "at": EIGHT, "machine": "mac"}
    (home / "busy.json").write_bytes(msgspec.json.encode(busy))
    where = workspace(tmp_path / "shop")
    slug = "export-notes-in-order"
    why = f"{merge_mark.BUSY_SINCE}{EIGHT:%Y-%m-%d %H:%M} UTC"
    old = replace(record(slug), release="0.4.26")
    marked = tasks.create(where.state, merge_mark.marked(old, why, EIGHT))
    shown = result(lem("task", "show", slug, cwd=where.checkout))
    assert shown["owner_review"] == msgspec.to_builtins(EIGHT)
    saved = tasks.read(where.state, slug)
    assert saved == marked
    assert merge.authority(saved, verdict=False) == merge.REVIEWS
    assert shown.get("autonomous", shown.get("alone")) is False
