"""A task that runs without the owner asks him nothing until its pull request, and Lem takes no
option for him (`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, criterion 2
and task 5): `lem ask put` in it is refused with nothing sent or written, and its criteria take
the rule of `model/criteria/alone_approval.py`, the personas' read on either track with no skip,
no `--small`, and `--alone` of the criteria that read read. A night's task asks him nothing
either (decision 40 of the task), and keeps its own approval, `approvers.by_night`: `--small`
refused for a request the night opened, and `--alone` with no read of the personas. A task that
runs with him has no `--alone`."""

from datetime import UTC, date, datetime
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.plannotator import FakePlannotator
from fakes.records import MOMENT, record
from lem.app.asks import criteria_ask, criteria_put, put, recorded
from lem.app.criteria import approve, persona, skipping
from lem.app.tasks import opening, shape
from lem.kernel.errors import Refusal
from lem.model.criteria import digest, reads
from lem.model.criteria.read import sheet_of
from lem.model.owner import alone
from lem.model.task.read import Queue
from lem.records.task import Shape
from lem.store import places, tasks
from unit.asks import world as asks

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record
    from lem.records.task import Task

# The plan's example: `/lem new Change the button text to Save --auto`.
BUTTON = "change-the-button-text-to-save"
SAVE = "Change the button text to Save"
OPEN = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)
LATER = datetime(2026, 12, 7, 11, 0, tzinfo=UTC)
NIGHT = date(2026, 12, 7)
FAST = Shape(type="feat", why="his words", track="small")
ONE_CRITERION = """## Acceptance criteria

Size: small, because it is one word of one button.

1. The button of the form says Save, not Submit.
"""
STANDARD_CRITERIA = """## Acceptance criteria

Size: full, because two controls change.

1. The button of the form says Save, not Submit.
2. The button that closes the form says Cancel.
"""
QUESTION = """# The button color

:::question
Does the button keep its color?

- [ ] Yes
- [ ] No

Recommended: Yes
:::
"""


def task(**fields: object) -> Task:
    return record(BUTTON, opened=OPEN, since=OPEN, **fields).task


@pytest.mark.parametrize(
    ("fields", "code"),
    [
        ({}, None),
        ({"autonomous": True, "mode": "alone", "mode_since": OPEN}, "autonomous"),
        ({"mode": "alone", "mode_since": LATER}, "autonomous"),
        ({"mode": "with-owner", "mode_since": LATER}, None),
        (
            {"autonomous": True, "night": NIGHT, "mode": "alone", "mode_since": OPEN},
            "autonomous",
        ),
        ({"night": NIGHT, "mode": "alone", "mode_since": OPEN}, "autonomous"),
        ({"night": NIGHT, "mode": "alone", "mode_since": LATER}, "autonomous"),
    ],
    ids=[
        "a task with him is asked",
        "a task the key opened asks nothing",
        "a task he sent alone on 0.4.26 asks nothing",
        "a task he took back on 0.4.26 is asked",
        "a night's task asks nothing",
        "a night's task of 0.4.26 asks nothing",
        "a night's task of 0.4.26 he sent alone again asks nothing",
    ],
)
def test_whether_a_task_asks_the_owner(
    fields: dict[str, object], code: str | None
) -> None:
    found = alone.unasked(task(**fields))
    assert (None if found is None else found.code) == code
    if found is not None:
        assert f"lem decisions log {BUTTON} --by lem" in found.fix


def keyed(checkout: Path) -> Record:
    """`lem task open change-the-button-text-to-save --ask "Change the button text to Save"
    --auto`, as `/lem new Change the button text to Save --auto` opens it, then shaped on the
    fast track, its interview under way."""
    asked = opening.Asked(slug=BUTTON, ask=SAVE, auto=True)
    made = opening.fresh(places.workspace(checkout), asked, None, OPEN)
    shaped = replace(made.task, status="shaping", shape=FAST, hold=asks.INTERVIEW)
    return tasks.create(checkout / places.STATE, replace(made, task=shaped))


def sheet(checkout: Path) -> Path:
    """The task's `criteria.md`, its one criterion written."""
    path = places.task_folder(checkout / places.STATE, BUTTON) / "criteria.md"
    path.write_text(ONE_CRITERION, encoding="utf-8")
    return path


def read_of(checkout: Path) -> None:
    """The personas' read of the one criterion, ended with two answers."""
    found = sheet_of(ONE_CRITERION, "criteria.md")
    persona.noted(
        checkout,
        BUTTON,
        ("done", "lem"),
        reads.Found(
            asked=2,
            answered=2,
            families=("opus",),
            criteria=1,
            flagged=0,
            digest=digest.of_texts(found.size, found.criteria),
        ),
    )


def refused(checkout: Path, asked: approve.Asked) -> str:
    with pytest.raises(Refusal) as caught:
        approve.approved(checkout, BUTTON, asked)
    return caught.value.code


def put_question(checkout: Path, inbox: FakePlannotator, slug: str = BUTTON) -> None:
    """The session's `lem ask put SLUG --file FILE` of `QUESTION`."""
    path = asks.ask_file(checkout.parent / "session", QUESTION)
    put.put(checkout, slug, recorded.Asked(path=path, claude=asks.SESSION), inbox)


def test_a_task_the_key_opened_asks_the_owner_nothing_and_takes_no_option_for_him(
    tmp_path: Path,
) -> None:
    checkout = asks.workspace(tmp_path / "shop")
    opened = keyed(checkout)
    inbox = FakePlannotator(session=asks.SESSION)
    with pytest.raises(Refusal) as caught:
        put_question(checkout, inbox)
    assert caught.value.code == "autonomous"
    assert "asks him nothing until its pull request" in caught.value.why
    after = tasks.read(checkout / places.STATE, BUTTON)
    assert inbox.messages == []
    assert after.task.asks == ()
    assert after.task.decisions == ()
    assert after.revision == opened.revision


def test_the_button_task_takes_the_fast_track_the_personas_read_and_alone_approves_it(
    tmp_path: Path,
) -> None:
    """The plan's example: `/lem new Change the button text to Save --auto` takes the fast
    track, the personas read its one criterion, `--small` is refused, and `--alone` approves
    it; its criteria's ask never goes to the owner, and the read is never skipped."""
    checkout = asks.workspace(tmp_path / "shop")
    keyed(checkout)
    with pytest.raises(Refusal) as skip:
        skipping.skipped(checkout, BUTTON, "yes")
    assert skip.value.code == "skip-alone"
    path = sheet(checkout)
    with pytest.raises(Refusal) as ask:
        criteria_put.put(checkout, BUTTON, asks.SESSION, FakePlannotator())
    assert ask.value.code == "goes-alone"
    assert refused(checkout, approve.Asked(by="lem")) == "goes-alone"
    assert refused(checkout, approve.Asked(by="alone", path=path)) == "not-read"
    read_of(checkout)
    made = approve.approved(checkout, BUTTON, approve.Asked(by="alone", path=path))
    assert (made.by, made.size, len(made.criteria)) == ("alone", "small", 1)
    after = tasks.read(checkout / places.STATE, BUTTON).task
    assert after.hold is None
    assert after.decisions == ()


def test_a_task_with_him_refuses_alone_and_names_why_and_the_fix(
    tmp_path: Path,
) -> None:
    checkout = asks.workspace(tmp_path / "shop")
    made = opening.fresh(
        places.workspace(checkout), opening.Asked(slug=BUTTON, ask=SAVE), None, OPEN
    )
    shaped = replace(made.task, status="shaping", shape=FAST, hold=asks.CRITERIA)
    tasks.create(checkout / places.STATE, replace(made, task=shaped))
    path = sheet(checkout)
    read_of(checkout)
    with pytest.raises(Refusal) as caught:
        approve.approved(checkout, BUTTON, approve.Asked(by="alone", path=path))
    assert caught.value.code == "with-owner"
    assert "runs with the owner" in caught.value.why
    assert f"lem criteria approve {BUTTON} --file FILE" in caught.value.fix
    assert "/lem new WORDS --auto" in caught.value.fix
    assert "go alone" not in caught.value.fix
    assert tasks.read(checkout / places.STATE, BUTTON).task.criteria.approvals == ()


def nights(checkout: Path) -> Record:
    """`lem task open SLUG --ask WORDS --night 2026-12-07`, shaped on the fast track: a request
    the night opened, so not the owner's own sentence (`app/criteria/mode.py`)."""
    asked = opening.Asked(slug=BUTTON, ask=SAVE, night="2026-12-07")
    made = opening.fresh(places.workspace(checkout), asked, None, OPEN)
    shaped = replace(made.task, status="shaping", shape=FAST, hold=asks.INTERVIEW)
    return tasks.create(checkout / places.STATE, replace(made, task=shaped))


@pytest.mark.parametrize("current", [False, True], ids=["legacy", "current"])
def test_a_nights_task_cannot_send_criteria_after_the_fast_track_grows(
    tmp_path: Path,
    *,
    current: bool,
) -> None:
    checkout = asks.workspace(tmp_path / "shop")
    if current:
        nights(checkout)
    else:
        asks.task(
            checkout, BUTTON, shape=FAST, night=NIGHT, mode="alone", mode_since=MOMENT
        )
    standard = replace(FAST, track="full", then="interview")
    shape.shaped(checkout, BUTTON, standard, Queue(wait="interview"))
    asks.folder_of(checkout, BUTTON).joinpath("criteria.md").write_text(
        STANDARD_CRITERIA, encoding="utf-8"
    )
    named = asks.criteria_named(checkout, BUTTON)
    given = criteria_ask.Given(explainer=named)
    before = asks.read(checkout, BUTTON)
    inbox = FakePlannotator(session=asks.SESSION)
    with pytest.raises(Refusal) as caught:
        criteria_put.put(checkout, BUTTON, asks.SESSION, inbox, given)
    assert caught.value.code == "goes-alone"
    assert inbox.messages == []
    assert asks.read(checkout, BUTTON) == before
    assert not (asks.folder_of(checkout, BUTTON) / "ask").exists()


def test_a_nights_task_keeps_by_night_and_asks_the_owner_nothing(
    tmp_path: Path,
) -> None:
    checkout = asks.workspace(tmp_path / "shop")
    opened = nights(checkout).task
    assert alone.night_path(opened)
    path = sheet(checkout)
    assert refused(checkout, approve.Asked(by="lem", path=path)) == "not-his"
    made = approve.approved(checkout, BUTTON, approve.Asked(by="alone", path=path))
    assert (made.by, made.size) == ("alone", "small")
    before = tasks.read(checkout / places.STATE, BUTTON)
    inbox = FakePlannotator(session=asks.SESSION)
    with pytest.raises(Refusal) as caught:
        put_question(checkout, inbox)
    assert caught.value.code == "autonomous"
    after = tasks.read(checkout / places.STATE, BUTTON)
    assert inbox.messages == []
    assert after.task.asks == ()
    assert after.revision == before.revision
