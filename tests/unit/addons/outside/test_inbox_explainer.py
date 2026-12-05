"""The explainer page of a merge that is the owner's, in his Inbox message (criteria 2 and 4 of
`docs/plans/2026-12-05-merge-messages-in-inbox-no-web-push.md`): attached for each reason of the
call; held while it is owed, for 20 minutes at most from the read; `branch.explainer = false`
gives no page, no hold and no line; the skill not found and no live session each give their
`Missing:` line and no hold; a page made after the send withdraws nothing; a page of an
earlier tip reaches no message of a later one; and a page the Inbox refuses is a `Missing:` line
in place of its `Attached:` line.

Each moment comes from the kernel's clock, as the other Inbox cases take theirs."""

from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.addons.inbox import explaining, prepare, refused, rules, snapshot, source
from lem.addons.inbox.messages import Door, Sent
from lem.addons.inbox.records import Entry, Look
from lem.app.landing import explainer_files
from lem.app.owner import forge
from lem.app.owner.looking import Looked
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.landing import explainer
from lem.model.owner import waiting
from lem.model.owner.looks import Look as TaskLook
from lem.model.owner.looks import MergeBasis, Session
from lem.records.landing.explainer import Page
from lem.store import places
from unit.landing.merges import alone, opened
from unit.landing.worlds import BASE, READ, TIP, TREE

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.messages import Payload
    from lem.records.record import Record

OPEN = Door(
    running=True, url="http://127.0.0.1:19080", tailnet_url="https://phone.test.invalid"
)
NOW = clock.now()
BOARD = "https://board.test.invalid"
BASIS = MergeBasis(tree=TREE, base=BASE, land="agent")
OTHER_TIP = "2" * 40
SKILL = "plannotator-visual-explainer"
CRITERION_4 = (
    "Missing: the explainer page, because the skill plannotator-visual-explainer is not "
    "installed for Claude Code; run lem doctor"
)
LATE_LINE = "Missing: the explainer page, because it was not made in 20 minutes."
NO_SESSION_LINE = (
    "Missing: the explainer page, because no session of the task runs to make it."
)


def timed(record: Record, at: object = NOW) -> Record:
    """The record with each read of the merge agent made at `at`."""
    landing = record.landing
    assert landing is not None
    reads = tuple(replace(one, at=at) for one in landing.reads)
    return replace(record, landing=replace(landing, reads=reads))


def careful_not_green() -> Record:
    """A careful change that is not green: its read said merge."""
    record = alone()
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    proposed = replace(landing.proposed, careful=True)
    return replace(record, landing=replace(landing, proposed=proposed))


def reviewed_by_him() -> Record:
    """A green change he said he reviews ("I review this one")."""
    record = opened()
    return replace(record, task=replace(record.task, owner_review=MOMENT))


def called() -> Record:
    """A green change the merge agent calls him on, for a look that is his."""
    call = replace(
        READ, verdict="call", why="The row's colors are a look of the owner's."
    )
    return opened(reads=(call,))


# Each reason the merge is his, with the record and the basis of its look.
REASONS = {
    "a careful change that is not green": (careful_not_green, BASIS),
    "a change that is not green": (alone, BASIS),
    "branch.land owner": (opened, replace(BASIS, land="owner")),
    "his I review this one": (reviewed_by_him, BASIS),
    "the merge agent's call on a green change": (called, BASIS),
}


def look_of(
    record: Record, basis: MergeBasis = BASIS, *, live: bool = True
) -> TaskLook:
    """The task as the board server's look reads it, with its session."""
    return TaskLook(
        record=timed(record), basis=basis, session=Session(live=live, since=NOW)
    )


def facts_of(
    found: TaskLook, at: timedelta = timedelta(minutes=5), *, live: bool = True
) -> source.RowFacts:
    """The owner's merge row of the look `found`, `at` after the read."""
    now = NOW + at
    (row,) = (one for one in waiting.rows((found,), now=now) if one.kind == "merge")
    return source.RowFacts(
        row=row, look=found, claude="the-session" if live else None, now=now
    )


def here_of(tmp_path: Path, record: Record) -> Here:
    """A workspace with the task's folder."""
    state = tmp_path / ".lem" / "state"
    git = ModelGit(checkout=tmp_path)
    called_here = Here(
        where=places.Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    called_here.folder(record.task.slug).mkdir(parents=True)
    return called_here


@pytest.fixture
def skill(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A home whose Claude Code loads the skill, as the board server's environment names it."""
    home = tmp_path / "home"
    found = home / ".claude" / "skills" / SKILL / "SKILL.md"
    found.parent.mkdir(parents=True)
    found.write_text("# the skill\n", encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    return home


@pytest.fixture
def no_skill(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A home whose Claude Code does not load the skill."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    return home


def made(here: Here, slug: str, tip: str = TIP) -> None:
    """The builder's page of `tip`, and its end on record."""
    folder = here.folder(slug) / explainer.FOLDER / tip
    folder.mkdir(parents=True, exist_ok=True)
    (folder / explainer.PAGE).write_text("<html>the page</html>", encoding="utf-8")
    page = Page(tip=tip, made=True, at=NOW)
    (folder / explainer.RECORD).write_bytes(msgspec.json.encode(page))


def held(here: Here, found: source.RowFacts) -> frozenset[str]:
    """The merge rows the look holds for their page."""
    return explaining.held(here.folder, (found,), explaining.skill_of(here))


def waits(
    monkeypatch: pytest.MonkeyPatch, here: Here, found: source.RowFacts
) -> tuple[str, ...]:
    """The keys of the waits the board server's look makes."""
    monkeypatch.setattr(snapshot.door, "status", lambda: OPEN)
    seen = Looked(looks=(found.look,), forge=forge.Look())
    look = snapshot.look_of(
        (found,), seen, found.now, frozenset(), paged=held(here, found)
    )
    return tuple(wait.key for wait in look.waits)


def drafted(here: Here, found: source.RowFacts) -> Payload:
    """The payload of the merge's message."""
    wait = source.wait_of(found)
    assert wait is not None
    entry = prepare.prepare(here, BOARD, (found,), wait)
    assert entry.payload is not None
    return entry.payload


def page_of(here: Here, slug: str, tip: str = TIP) -> str:
    """The absolute path of the page of `tip`."""
    folder = here.folder(slug).resolve()
    return str(folder / explainer_files.named(tip, explainer.PAGE))


@pytest.mark.usefixtures("skill")
@pytest.mark.parametrize("reason", list(REASONS))
def test_criterion_2_each_reason_of_the_call_holds_the_question_and_then_attaches_the_page(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reason: str
) -> None:
    make, basis = REASONS[reason]
    found = facts_of(look_of(make(), basis))
    slug = found.row.task
    here = here_of(tmp_path, found.look.record)
    assert waits(monkeypatch, here, found) == ()
    made(here, slug)
    assert waits(monkeypatch, here, found) == (found.row.key,)
    payload = drafted(here, found)
    line = (
        f"Attached: the explainer page, `{explainer_files.named(TIP, explainer.PAGE)}`."
    )
    assert line in payload.body
    assert page_of(here, slug) in payload.attachments
    assert "Missing: the explainer page" not in payload.body


@pytest.mark.usefixtures("skill")
def test_criterion_2_the_setting_off_gives_no_page_no_hold_and_no_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = facts_of(look_of(called(), replace(BASIS, explainer=False)))
    here = here_of(tmp_path, found.look.record)
    made(here, found.row.task)
    assert waits(monkeypatch, here, found) == (found.row.key,)
    payload = drafted(here, found)
    assert "explainer" not in payload.body
    assert payload.attachments == ()


@pytest.mark.usefixtures("no_skill")
def test_criterion_4_the_skill_not_found_gives_its_missing_line_and_no_hold(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = facts_of(look_of(called()))
    here = here_of(tmp_path, found.look.record)
    assert waits(monkeypatch, here, found) == (found.row.key,)
    payload = drafted(here, found)
    assert f"{CRITERION_4}." in payload.body.splitlines()
    assert ":::question" in payload.body


@pytest.mark.usefixtures("skill")
def test_criterion_4_no_live_session_gives_its_missing_line_and_no_hold(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = facts_of(look_of(called(), live=False), live=False)
    here = here_of(tmp_path, found.look.record)
    assert waits(monkeypatch, here, found) == (found.row.key,)
    payload = drafted(here, found)
    assert NO_SESSION_LINE in payload.body.splitlines()


@pytest.mark.usefixtures("skill")
def test_criterion_4_the_hold_ends_20_minutes_after_the_read_with_its_missing_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    task = look_of(called())
    just_before = facts_of(task, explainer.LIMIT - timedelta(seconds=1))
    here = here_of(tmp_path, task.record)
    assert waits(monkeypatch, here, just_before) == ()
    at_limit = facts_of(task, explainer.LIMIT)
    assert waits(monkeypatch, here, at_limit) == (at_limit.row.key,)
    payload = drafted(here, at_limit)
    assert LATE_LINE in payload.body.splitlines()
    assert ":::question" in payload.body


@pytest.mark.usefixtures("skill")
def test_a_page_given_up_goes_with_its_reason_at_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = facts_of(look_of(called()))
    here = here_of(tmp_path, found.look.record)
    record = here.folder(found.row.task) / explainer_files.named(TIP, explainer.RECORD)
    record.parent.mkdir(parents=True)
    gave_up = Page(tip=TIP, made=False, why="the pull request did not load", at=NOW)
    record.write_bytes(msgspec.json.encode(gave_up))
    assert waits(monkeypatch, here, found) == (found.row.key,)
    line = "Missing: the explainer page, because the pull request did not load."
    assert line in drafted(here, found).body.splitlines()


@pytest.mark.usefixtures("skill")
def test_a_page_made_after_the_send_withdraws_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = facts_of(look_of(called()), explainer.LIMIT)
    here = here_of(tmp_path, found.look.record)
    before = source.wait_of(found)
    assert before is not None
    payload = drafted(here, found)
    assert LATE_LINE in payload.body.splitlines()
    sent = Entry(
        wait=before,
        key=payload.idempotency_key,
        payload=payload,
        sent=Sent(message_id="m1"),
    )
    made(here, found.row.task)
    after = facts_of(found.look, explainer.LIMIT + timedelta(minutes=1))
    assert waits(monkeypatch, here, after) == (after.row.key,)
    wait = source.wait_of(after)
    assert wait == before
    look = Look(now=after.now, door=OPEN, waits=(wait,))
    acted = rules.decide(look, (sent,))
    assert (acted.withdraw, acted.forget, acted.retry, acted.send) == ((), (), (), ())


@pytest.mark.usefixtures("skill")
def test_a_page_of_an_earlier_tip_reaches_no_message_of_a_later_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = facts_of(look_of(called()))
    here = here_of(tmp_path, found.look.record)
    made(here, found.row.task, tip=OTHER_TIP)
    assert waits(monkeypatch, here, found) == ()
    late = facts_of(found.look, explainer.LIMIT)
    payload = drafted(here, late)
    assert OTHER_TIP not in payload.body
    assert page_of(here, found.row.task, OTHER_TIP) not in payload.attachments
    assert LATE_LINE in payload.body.splitlines()


@pytest.mark.usefixtures("skill")
def test_a_page_the_inbox_refuses_is_missing_and_no_longer_said_attached(
    tmp_path: Path,
) -> None:
    found = facts_of(look_of(called()))
    here = here_of(tmp_path, found.look.record)
    made(here, found.row.task)
    payload = drafted(here, found)
    page = page_of(here, found.row.task)
    index = payload.attachments.index(page)
    body = refused.unattached(payload, index, f"{page}: changed while it was read.")
    name = explainer_files.named(TIP, explainer.PAGE)
    assert (
        f"Missing: the explainer page, `{name}`, because the owner's Inbox refused it: "
        f"{page}: changed while it was read."
    ) in body.splitlines()
    assert "Attached: the explainer page" not in body
