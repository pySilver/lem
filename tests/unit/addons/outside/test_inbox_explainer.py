"""The explainer page of a merge that is the owner's, in his Inbox message (criteria 4 and 10 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): the question goes at once for each reason
of the call, with the page the proposal made; the saved page goes whatever the skill's state now,
a page of Lem 0.4.26 too; with no page, a `Missing:` line says why (given up, the skill not
installed, a pull request that Lem 0.4.26 opened); a page made after the send withdraws nothing; a
page of an earlier tip reaches no message of a later one; and a page the Inbox refuses is a
`Missing:` line in place of its `Attached:` line.

Of `docs/plans/2026-12-09-second-look-opens-with-what-changed.md`, criterion 6: every merge
question gives each decision taken for the owner, and none of his own.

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
from lem.addons.inbox import prepare, refused, rules, snapshot, source
from lem.addons.inbox.messages import Door, Sent
from lem.addons.inbox.records import Entry, Look
from lem.app.landing import explainer_files, merge_picks, pr_decisions
from lem.app.owner import forge
from lem.app.owner.looking import Looked
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.landing import explainer
from lem.model.owner import waiting
from lem.model.owner.looks import Look as TaskLook
from lem.model.owner.looks import MergeBasis, Session
from lem.records.landing.explainer import Page
from lem.store import guard, places
from unit.landing.merges import alone, opened
from unit.landing.proposals import taken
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
NOT_INSTALLED_LINE = (
    "Missing: the explainer page, because the skill plannotator-visual-explainer is not "
    "installed for Claude Code; run lem doctor."
)
OPENED_BEFORE_LINE = (
    "Missing: the explainer page, because the pull request was opened by Lem 0.4.26, before "
    "a page came with each proposal; its next proposal takes one."
)
# The end of a page as Lem 0.4.26 wrote it, with no round; TIP stands for its tip.
OLD_PAGE = '{"tip":"TIP","made":true,"at":"2026-12-07T10:00:00Z"}'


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
    """A workspace with the task's folder, in a state folder of this form, as the board
    server's look reads it."""
    state = tmp_path / ".lem" / "state"
    guard.writable(state)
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


def made(here: Here, slug: str, tip: str = TIP, *, old: bool = False) -> None:
    """The builder's page of `tip`, and its end on record: of round 1, or as Lem 0.4.26 wrote
    it, with no round (`old`). The end of round 1 is written as its keys, which a reader of
    either form reads: the Inbox reads no round."""
    folder = here.folder(slug) / explainer.FOLDER / tip
    folder.mkdir(parents=True, exist_ok=True)
    (folder / explainer.PAGE).write_text("<html>the page</html>", encoding="utf-8")
    if old:
        body = OLD_PAGE.replace("TIP", tip).encode()
    else:
        body = msgspec.json.encode({"tip": tip, "made": True, "at": NOW, "round": 1})
    (folder / explainer.RECORD).write_bytes(body)


def waits(
    monkeypatch: pytest.MonkeyPatch, here: Here, found: source.RowFacts
) -> tuple[str, ...]:
    """The keys of the waits the board server's look makes of the task of `found` in `here`,
    by its own gather, with the task's Claude Code session as `found` names it."""
    monkeypatch.setattr(snapshot.door, "status", lambda: OPEN)
    sessions = {found.row.task: found.claude} if found.claude else {}
    monkeypatch.setattr(snapshot, "live_of", lambda *_: sessions)
    seen = Looked(looks=(found.look,), forge=forge.Look())
    look = snapshot.gather(here, seen, found.now).look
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


def attached_line() -> str:
    """The line of the page of `TIP` attached."""
    return (
        f"Attached: the explainer page, `{explainer_files.named(TIP, explainer.PAGE)}`."
    )


@pytest.mark.usefixtures("skill")
@pytest.mark.parametrize("reason", list(REASONS))
def test_criterion_4_each_reason_of_the_call_sends_the_question_at_once_with_the_page(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reason: str
) -> None:
    make, basis = REASONS[reason]
    found = facts_of(look_of(make(), basis), timedelta(seconds=1))
    slug = found.row.task
    here = here_of(tmp_path, found.look.record)
    made(here, slug)
    assert waits(monkeypatch, here, found) == (found.row.key,)
    payload = drafted(here, found)
    assert attached_line() in payload.body
    assert page_of(here, slug) in payload.attachments
    assert "Missing: the explainer page" not in payload.body


@pytest.mark.usefixtures("no_skill")
def test_criterion_10_a_page_of_lem_0_4_26_goes_with_his_question_whatever_the_skill(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = facts_of(look_of(called()), timedelta(seconds=1))
    here = here_of(tmp_path, found.look.record)
    made(here, found.row.task, old=True)
    assert waits(monkeypatch, here, found) == (found.row.key,)
    payload = drafted(here, found)
    assert attached_line() in payload.body
    assert page_of(here, found.row.task) in payload.attachments


@pytest.mark.usefixtures("skill")
def test_criterion_10_a_pull_request_that_lem_0_4_26_opened_goes_at_once_with_its_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = facts_of(look_of(called()), timedelta(seconds=1))
    here = here_of(tmp_path, found.look.record)
    assert waits(monkeypatch, here, found) == (found.row.key,)
    payload = drafted(here, found)
    assert OPENED_BEFORE_LINE in payload.body.splitlines()
    assert ":::question" in payload.body


@pytest.mark.usefixtures("no_skill")
def test_the_skill_not_found_and_no_page_give_its_missing_line_at_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    found = facts_of(look_of(called()))
    here = here_of(tmp_path, found.look.record)
    assert waits(monkeypatch, here, found) == (found.row.key,)
    payload = drafted(here, found)
    assert NOT_INSTALLED_LINE in payload.body.splitlines()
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
    found = facts_of(look_of(called()))
    here = here_of(tmp_path, found.look.record)
    before = source.wait_of(found)
    assert before is not None
    payload = drafted(here, found)
    assert OPENED_BEFORE_LINE in payload.body.splitlines()
    sent = Entry(
        wait=before,
        key=payload.idempotency_key,
        payload=payload,
        sent=Sent(message_id="m1"),
    )
    made(here, found.row.task)
    after = facts_of(found.look, timedelta(minutes=30))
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
    assert waits(monkeypatch, here, found) == (found.row.key,)
    payload = drafted(here, found)
    assert OTHER_TIP not in payload.body
    assert page_of(here, found.row.task, OTHER_TIP) not in payload.attachments
    assert OPENED_BEFORE_LINE in payload.body.splitlines()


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


@pytest.mark.usefixtures("skill")
def test_criterion_6_his_merge_question_gives_each_decision_taken_for_him_and_not_his_own(
    tmp_path: Path,
) -> None:
    decisions = (
        taken(2, "out of scope: the CSV export", "left out of this task", "lem"),
        taken(3, "where a date is cut", "at the day", "lead"),
        taken(4, "who merges the task", "the owner", "owner"),
    )
    record = called()
    record = replace(record, task=replace(record.task, decisions=decisions))
    found = facts_of(look_of(record))
    here = here_of(tmp_path, found.look.record)
    lines = drafted(here, found).body.splitlines()
    one_lab = merge_picks.one_lab_of(found.look.record)
    lem, lead, his = (pr_decisions.line_of(one, one_lab) for one in decisions)
    assert lem in lines
    assert lead in lines
    assert his not in lines
