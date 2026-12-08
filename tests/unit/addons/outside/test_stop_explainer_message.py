"""The Inbox message of a safety stop and of a plan to read opens with its explainer page and
carries it (task 3 of `docs/plans/2026-12-07-explainer-at-each-approval.md`, criteria 3 and 10).

The board's server takes the page that the stop's command accepted, by the name its record keeps
(the `Breaker` decision, the `OwnerHold` of the plan), never the newest file of the folder. The
message opens with "Explainer:", the page's board address on the tailnet and its absolute path,
the line an ask carries too; with the door closed, the path alone. The page is attached. A page
that is gone is a `Missing:` line under it, and the question goes all the same. A stop of release
0.4.26, which names no page, gets the message that release sent: no "Explainer:" line, and no
page attached."""

from typing import TYPE_CHECKING

from fakes import records
from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.addons.inbox import source
from lem.addons.inbox.prepare import prepare
from lem.app.sessions.here import Here
from lem.kernel import clock
from lem.model.owner.looks import Look, Row, Session
from lem.records.decisions import Breaker
from lem.records.holds import BreakerHold, OwnerHold
from lem.records.work import Plan
from lem.store.places import Workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.addons.inbox.messages import Payload
    from lem.model.owner.looks import Kind

SLUG = "gift-note-in-export"
NOW = clock.now()
# The workspace's address on the board's tailnet, as the server's look has it.
SPACE = "https://mac.tail.test.invalid/mac/shop/"
PAGE = (
    "<!DOCTYPE html>\n<html><head><title>The stop</title></head><body></body></html>\n"
)
DOCUMENT = "# The table cannot take the note\n\n## The options\n\nA or B.\n"
# The line that opens the message of a plan that waits with no summary in the task's folder.
NO_SUMMARY = "This plan waited before Lem asked for a summary: read the attached plan."


def here_of(tmp_path: Path) -> Here:
    """The places of a workspace in `tmp_path`, with the task's folder made."""
    state = tmp_path / ".lem" / "state"
    git = ModelGit(checkout=tmp_path)
    called = Here(
        where=Workspace(checkout=tmp_path, lem=state.parent, state=state),
        ports=fake_ports(git, LocalForge(remote=git)),
    )
    called.folder(SLUG).mkdir(parents=True)
    return called


def kept(called: Here, name: str) -> Path:
    """The page `name` in the task's `explainer/` folder, as `lem task explainer` keeps it."""
    path = called.folder(SLUG) / "explainer" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PAGE, encoding="utf-8")
    return path


def facts_of(kind: Kind, **task: object) -> source.RowFacts:
    """The row of `kind` of the task, whose session lives."""
    record = records.record(SLUG, **task)
    row = Row(kind=kind, key=f"{kind}:{SLUG}", task=SLUG, since=NOW)
    look = Look(record=record, session=Session(live=True, since=NOW))
    return source.RowFacts(row=row, look=look, claude="lead", now=NOW)


def breaker_facts(called: Here, explainer: str | None) -> source.RowFacts:
    """Safety stop 1 of the task, which holds it, with the page `explainer` on its record."""
    tripped = Breaker(
        id=1,
        at=NOW,
        cause="criteria",
        what="The table cannot take the note",
        document="breaker-1.md",
        handoff="handoff.md",
        explainer=explainer,
    )
    (called.folder(SLUG) / "breaker-1.md").write_text(DOCUMENT, encoding="utf-8")
    hold = BreakerHold(number=1, since=NOW)
    return facts_of("breaker", status="building", decisions=(tripped,), hold=hold)


def plan_facts(explainer: str | None) -> source.RowFacts:
    """The plan of the task that waits for the owner's read, with the page `explainer` on its
    hold."""
    hold = OwnerHold(
        on="plan", line="the owner reads the plan", since=NOW, explainer=explainer
    )
    plan = Plan(path="docs/plans/2026-12-07-gift-note-in-export.md", tasks=2)
    return facts_of("plan", status="planned", hold=hold, plan=plan)


def sent(called: Here, found: source.RowFacts, link: str | None = SPACE) -> Payload:
    """The message the server prepares for the row of `found`."""
    wait = source.wait_of(found)
    assert wait is not None
    entry = prepare(called, link, (found,), wait)
    assert entry.payload is not None
    return entry.payload


def line_of(called: Here, name: str, *, linked: bool = True) -> str:
    """The "Explainer:" line of the page `name`, with its board address on the tailnet."""
    path = called.folder(SLUG) / "explainer" / name
    if not linked:
        return f"Explainer: `{path}`"
    address = f"{SPACE}tasks/{SLUG}/explainer/{name}"
    return f"Explainer: [{name}]({address}) `{path}`"


def test_criterion_3_the_message_of_safety_stop_1_opens_with_its_page_and_carries_it(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    page = kept(called, "breaker-1.html")
    kept(called, "breaker-2.html")
    message = sent(called, breaker_facts(called, "breaker-1.html"))
    first, rest = message.body.split("\n\n", 1)
    assert first == line_of(called, "breaker-1.html")
    assert rest.startswith(
        "The table cannot take the note\n\n:::question\nHelp or Drop?"
    )
    assert message.attachments == (str(page.resolve()),)


def test_criterion_3_the_message_of_a_plan_to_read_opens_with_its_page_and_carries_it(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    page = kept(called, "plan-1.html")
    message = sent(called, plan_facts("plan-1.html"))
    first, rest = message.body.split("\n\n", 1)
    assert first == line_of(called, "plan-1.html")
    assert rest.startswith(f"{NO_SUMMARY}\n\n:::question\nBuild the plan of")
    assert str(page.resolve()) in message.attachments


def test_with_the_door_closed_the_line_of_the_page_holds_its_path_alone(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    page = kept(called, "breaker-1.html")
    message = sent(called, breaker_facts(called, "breaker-1.html"), link=None)
    assert message.body.startswith(
        f"{line_of(called, 'breaker-1.html', linked=False)}\n\n"
    )
    assert message.attachments == (str(page.resolve()),)


def test_a_page_that_is_gone_is_its_missing_line_and_the_question_still_goes(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    message = sent(called, breaker_facts(called, "breaker-1.html"))
    assert message.body.startswith(
        f"{line_of(called, 'breaker-1.html')}\n\n"
        "Missing: the explainer page, `explainer/breaker-1.html`, because it is not in "
        "the task's folder.\n\nThe table cannot take the note\n\n:::question\nHelp or Drop?"
    )
    assert message.attachments == ()


def test_criterion_10_a_stop_of_0_4_26_gets_its_message_with_no_page(
    tmp_path: Path,
) -> None:
    called = here_of(tmp_path)
    kept(called, "breaker-1.html")
    kept(called, "plan-1.html")
    breaker = sent(called, breaker_facts(called, None))
    assert breaker.body.startswith(
        "The table cannot take the note\n\n:::question\nHelp or Drop?"
    )
    assert "Explainer:" not in breaker.body
    assert breaker.attachments == ()
    plan = sent(called, plan_facts(None))
    assert plan.body.startswith(f"{NO_SUMMARY}\n\n:::question\nBuild the plan of")
    assert "Explainer:" not in plan.body
    assert not any("explainer" in path for path in plan.attachments)
