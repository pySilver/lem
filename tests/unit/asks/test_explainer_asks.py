"""An explainer only where the owner approves (task 1 of
`docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`): criterion 1, a question page
goes to him with no explainer; criterion 5, his words that ask for an explainer of a page are no
answer; criterion 3, the change of a criterion with a chart on record is
a page, which is stopped without its explainer. The criteria's page with none is still stopped,
and so is the ask of a change of a criterion that shows a picture (task 2 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`)."""

import json
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.plannotator import FakePlannotator
from lem.app.asks import (
    criteria_ask,
    criteria_put,
    explained,
    moving,
    page_start,
    took_inbox,
)
from lem.app.asks.change_put import Asking
from lem.app.asks.page_where import Where
from lem.app.criteria import approve
from lem.app.decisions import criterion
from lem.app.decisions.writing import updated
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.asks import explaining
from lem.model.decisions.criterion import Asked
from lem.ports.plannotator_pages import Annotated
from lem.ports.plannotator_threads import ThreadAnswer
from lem.records.asks import Ask
from lem.records.decisions import Breaker, Taken
from lem.store import places
from unit.asks import pages, world
from unit.criteria import world as criteria_world
from unit.criteria.world import FULL

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """The task in its interview, a talk: a line waits in the session, and a page goes to
    the task's Inbox thread."""
    found = world.workspace(tmp_path / "shop")
    world.task(found)
    return found


@pytest.fixture
def fake() -> FakePlannotator:
    return FakePlannotator(session=world.SESSION)


def where_of(checkout: Path) -> Where:
    """The task as `lem ask page` finds it."""
    folder = world.folder_of(checkout)
    return Where(state=checkout / places.STATE, slug=world.SLUG, folder=folder)


# ---- criterion 1: a question page goes to the owner with no explainer ----


@pytest.mark.parametrize("talk", [True, False], ids=["interview", "inbox"])
def test_criterion_1_a_question_page_with_no_explainer_goes_to_the_owner(
    tmp_path: Path, fake: FakePlannotator, *, talk: bool
) -> None:
    """The interview's page of three questions, a talk's page, goes to the task's Inbox thread
    and is shown over the session; a page of a task that is no talk, such as a choice after an
    investigation, goes to his Inbox alone. Neither names an explainer."""
    found = world.workspace(tmp_path / "shop")
    if talk:
        world.task(found)
    else:
        world.inbox_task(found)
    path = world.ask_file(tmp_path / "session", world.INTERVIEW_ASK)
    done = world.put_ask(found, fake, path, named=explained.NONE)
    ask = world.ask_of(found)
    assert (done.kind, ask.place, ask.at_mac) == ("page", "inbox", talk)
    assert (ask.explainer, ask.attachments) == (None, ())
    assert explaining.PREFIX not in (world.folder_of(found) / ask.path).read_text(
        encoding="utf-8"
    )
    assert len(fake.messages) == 1
    assert fake.messages[0][1].attachments == ()
    if talk:
        assert f"lem ask page {world.SLUG} {ask.id}" in done.say


# ---- criterion 5: his words that ask for an explainer are no answer ----

# The interview's page with one more question, in words.
WORDED_ASK = f"""{world.INTERVIEW_ASK}
:::question-text
What does the export's file name say?
:::
"""


def test_criterion_5_his_explain_this_in_the_inbox_records_no_answer_and_asks_for_the_page(
    checkout: Path, fake: FakePlannotator, tmp_path: Path
) -> None:
    """His reply in the task's Inbox thread picks A on the first question and says "Explain
    this." in the box of the question in words: the take records his pick, records no answer
    for the question in words, which still waits, and gives it as one that asks for an
    explainer, once."""
    path = world.ask_file(tmp_path / "session", WORDED_ASK)
    world.put_ask(checkout, fake, path)
    ask = world.ask_of(checkout)
    assert ask.receipt is not None
    first, *_, worded = (f"{ask.receipt.message_id}/{one.key}" for one in ask.questions)
    answers = {
        first: ThreadAnswer(selected=("A",)),
        worded: ThreadAnswer(text="Explain this."),
    }
    reply = fake.owner_answers(ask.receipt.thread_id, answers, "")
    took = took_inbox.took(checkout, world.SLUG, reply, fake)
    now = world.ask_of(checkout)
    assert [one.state for one in now.questions] == ["answered", "open", "open", "open"]
    assert now.questions[-1].answer is None
    assert took.explain == (f"{ask.id}/4",)
    again = took_inbox.took(checkout, world.SLUG, None, fake)
    assert (again.recorded, again.explain) == ((), ())
    assert world.ask_of(checkout).questions[-1].state == "open"


def test_criterion_5_his_explain_this_on_a_page_the_move_took_asks_for_the_page(
    checkout: Path, tmp_path: Path
) -> None:
    """Review 1, must-fix 1: the talk's page at the Mac printed "Explain this." under Other on
    its first question just before a move took its questions to the Inbox. The take reads it on
    the moved question that carries the page's: no answer, no words left unread, and that
    question's key in `took.explain`."""
    fake = pages.pages()
    tree = pages.tree()
    mac = pages.mac_of(fake, tree, tmp_path)
    path = world.ask_file(tmp_path / "session", world.TWO_ASK)
    ask = world.session_page(checkout, path)
    asked = world.answer(1, ask.questions[0].prompt, "Answer: Other: Explain this.")
    fake.rounds = 1
    fake.annotate_ends["page"] = Annotated(feedback=world.feedback(asked))
    state = (checkout / places.STATE, world.SLUG)
    tree.then = lambda: moving.sent(fake, state, clock.now())
    paged = pages.shown(checkout, ask.id, mac)
    (moved,) = [one for one in world.read(checkout).task.asks if one.moved_from]
    assert moved.questions[0].state == "open"
    assert paged.took is not None
    assert paged.took.unread == ()
    assert paged.took.explain == (f"{moved.id}/1",)


# ---- the criteria's page with no explainer is stopped, as before ----


def test_the_criteria_page_with_no_explainer_is_stopped_and_nothing_stays(
    tmp_path: Path, fake: FakePlannotator
) -> None:
    """The guard of the approval's explainer (criterion 2 of
    `docs/plans/2026-12-12-explainers-for-criteria-and-merge-only.md`), moved here from the
    interview's page, which no longer needs one."""
    found = world.workspace(tmp_path / "shop")
    world.criteria_task(found, FULL)
    given = criteria_ask.Given(explainer=explained.NONE)
    with pytest.raises(Refusal) as refused:
        criteria_put.put(found, world.SLUG, world.SESSION, fake, given)
    assert refused.value.code == "explainer-missing"
    assert world.read(found).task.asks == ()
    assert not any((world.folder_of(found) / "ask").glob("*"))
    assert fake.messages == []


def test_criterion_1_a_page_of_the_release_before_in_the_session_opens(
    checkout: Path, fake: FakePlannotator
) -> None:
    path = world.ask_file(checkout.parent / "session", world.INTERVIEW_ASK)
    ask = world.session_page(checkout, path)
    assert (ask.place, ask.explainer) == ("session", "question-1.html")
    opened = page_start.checked(where_of(checkout), ask.id, fake, again=False)
    assert opened.id == ask.id


# ---- criterion 1: the ask of a change of a criterion that shows a picture is a page ----

WAS = 'An order with no gift note has an empty cell, not the word "None".'
NOW = "An order with no gift note has an empty cell."
PICTURE = "![The row](media/row.png)"
# The owner's help on breaker 1, the decision that led to the change.
HELP = 2


def helped(tmp_path: Path, text: str) -> Path:
    """A building task with the criteria `text` approved, stopped at breaker 1, which the
    owner's help, decision 2, settled."""
    found = criteria_world.workspace(tmp_path / "shop")
    slug = criteria_world.SLUG
    criteria_world.task(found, status="building")
    sheet = criteria_world.sheet(found, text)
    approve.approved(found, slug, approve.Asked(by="owner", path=sheet))
    stopped = Breaker(
        id=1,
        at=criteria_world.EARLY,
        cause="criteria",
        what="The empty cell",
        document="breaker-1.md",
        handoff="handoff.md",
    )
    helped = Taken(
        id=HELP,
        at=criteria_world.EARLY,
        what="The empty cell",
        chose="drop the word None from the criterion",
        why="his words",
        by="owner",
        breaker=1,
    )
    decided = (*criteria_world.read(found).task.decisions, stopped, helped)
    updated(
        found / places.STATE,
        slug,
        lambda found_record: msgspec.structs.replace(
            found_record,
            task=msgspec.structs.replace(found_record.task, decisions=decided),
        ),
    )
    return found


@pytest.fixture
def pictured(tmp_path: Path) -> Path:
    """The helped task, its criterion 2 with a picture of the task's `media/`."""
    slug = criteria_world.SLUG
    found = helped(tmp_path, FULL.replace(f"{WAS}\n", f"{WAS}\n   {PICTURE}\n"))
    picture = world.folder_of(found, slug) / "media" / "row.png"
    picture.parent.mkdir()
    picture.write_bytes(b"\x89PNG row")
    return found


def pictured_change() -> Asked:
    """His help's change of criterion 2, whose picture makes its ask a page
    (`model/asks/kind.py`)."""
    return Asked(
        how="changed",
        number=2,
        was=f"{WAS}\n{PICTURE}",
        now=f"{NOW}\n{PICTURE}",
        why="the owner's help on breaker 1",
        decision=HELP,
    )


def test_criterion_1_a_change_whose_criterion_holds_a_picture_is_stopped_without_its_explainer(
    pictured: Path,
) -> None:
    """Review 2 of explainer-at-each-approval, must-fix 1: nothing of the change is written."""
    fake = FakePlannotator(inbox_runs=False)
    slug = criteria_world.SLUG
    before = criteria_world.read(pictured)
    asking = Asking(typed=True, claude=world.SESSION)
    with pytest.raises(Refusal) as refused:
        criterion.recorded(pictured, slug, pictured_change(), (asking, fake))
    assert refused.value.code == "explainer-missing"
    assert "is a page for the owner" in refused.value.why
    assert criteria_world.read(pictured) == before
    assert not (world.folder_of(pictured, slug) / "ask").exists()
    assert fake.messages == []


# ---- criterion 3: a change of a criterion with a chart on record is an approval's page ----

CHART = """flowchart TD
  A["An order"] --> B{"Has it a gift note?"}
  B -->|"yes"| C["The note in its cell"]
  B -->|"no"| D["An empty cell"]"""


@pytest.fixture
def charted(tmp_path: Path) -> Path:
    """The helped task, its criterion 2 with a chart under it, which the approval keeps as the
    criterion's chart and not as a part of its text."""
    fence = "\n".join(f"   {row}" for row in ("```mermaid", *CHART.splitlines(), "```"))
    found = helped(tmp_path, FULL.replace(f"{WAS}\n", f"{WAS}\n\n{fence}\n"))
    (approval,) = criteria_world.read(found).task.criteria.approvals
    assert (approval.criteria[1].text, approval.criteria[1].chart) == (WAS, CHART)
    return found


def test_criterion_3_a_change_of_a_charted_criterion_needs_its_explainer(
    charted: Path,
) -> None:
    """Breaker 1's help changes the words of criterion 2, whose chart is on record and in
    neither text: the session puts the change with no explainer, and Lem refuses it and writes
    nothing. Put with its explainer, the change's ask is a page that shows the chart."""
    fake = FakePlannotator(inbox_runs=False)
    slug = criteria_world.SLUG
    change = Asked(
        how="changed",
        number=2,
        was=WAS,
        now=NOW,
        why="the owner's help on breaker 1",
        decision=HELP,
    )
    before = criteria_world.read(charted)
    with pytest.raises(Refusal) as refused:
        criterion.recorded(
            charted, slug, change, (Asking(typed=True, claude=world.SESSION), fake)
        )
    assert refused.value.code == "explainer-missing"
    assert criteria_world.read(charted) == before
    assert not (world.folder_of(charted, slug) / "ask").exists()
    asking = Asking(
        typed=True, claude=world.SESSION, explainer=world.explainer(charted, slug)
    )
    done = criterion.recorded(charted, slug, change, (asking, fake))
    ask = next(
        one for one in criteria_world.read(charted).task.asks if one.id == done.ask
    )
    assert (ask.kind, ask.explainer) == ("page", asking.explainer.name)
    stored = (world.folder_of(charted, slug) / ask.path).read_text(encoding="utf-8")
    assert CHART.splitlines()[1].strip() in stored
    assert fake.messages == []


def test_criterion_5_his_explain_this_on_a_changed_criterion_is_words_and_keeps_its_ask(
    charted: Path,
) -> None:
    """Review 1, must-fix 2: Lem asks his Yes or No on breaker 1's change of criterion 2 in his
    Inbox, and he writes "Explain this." in the answer's box with no pick. No request for an
    explainer: his words come back for the session's read, so the session never closes the
    change's ask, which still waits."""
    fake = FakePlannotator(session=world.SESSION)
    slug = criteria_world.SLUG
    change = Asked(
        how="changed",
        number=2,
        was=WAS,
        now=NOW,
        why="the owner's help on breaker 1",
        decision=HELP,
    )
    asking = Asking(claude=world.SESSION, explainer=world.explainer(charted, slug))
    done = criterion.recorded(charted, slug, change, (asking, fake))
    ask = next(
        one for one in criteria_world.read(charted).task.asks if one.id == done.ask
    )
    assert (ask.place, ask.change is not None) == ("inbox", True)
    assert ask.receipt is not None
    (question,) = ask.questions
    answers = {
        f"{ask.receipt.message_id}/{question.key}": ThreadAnswer(text="Explain this.")
    }
    reply = fake.owner_answers(ask.receipt.thread_id, answers, "")
    took = took_inbox.took(charted, slug, reply, fake)
    assert len(took.unread) == 1
    assert took.explain == ()
    now = next(
        one for one in criteria_world.read(charted).task.asks if one.id == ask.id
    )
    assert now.questions[0].state == "open"


# ---- the two-release rule: an ask of the release before names no explainer ----


def test_an_ask_of_the_release_before_reads_with_no_explainer_and_keeps_its_keys() -> (
    None
):
    old = msgspec.json.decode(msgspec.json.encode(world.OLD_ASK), type=Ask)
    assert old.explainer is None
    written = json.loads(msgspec.json.encode(old))
    assert "explainer" not in written
    assert world.keys_of(world.OLD_ASK) <= world.keys_of(written)
