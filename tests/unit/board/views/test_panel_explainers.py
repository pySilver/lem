"""The card Explainers on a task's Overview
(`docs/plans/2026-12-13-one-current-explainer-on-the-panel.md`): one current page, picked from the
task's state, and every other explainer page of the task's `explainer/` folder in a fold, newest
first, each with its `<title>`, what it is for and, for a merge page, its commit, linked to its
view over the board (criterion 4); the page of the merged tip of a landed task (criterion 1); and
the page of a decision that waits for the owner (criterion 2)."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views.facts import Stat
from lem.board.views.panel.panel import panel
from lem.records.asks import Ask, Question
from lem.records.landing.merge import Merged
from lem.records.landing.record import Landing
from unit.board.views.small import NOW, task, world

if TYPE_CHECKING:
    from lem.board.inputs.explainer import Explainers
    from lem.board.views.world import Seen

TIP = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"
# The tip of a later round, proposed after `TIP`.
LATER = "b2c3d4e5f60718293a4b5c6d7e8f9012345678a1"
# The merge commit on the base, which has no page.
MERGE_COMMIT = "c3d4e5f60718293a4b5c6d7e8f9012345678a1b2"
BASE = "d4e5f60718293a4b5c6d7e8f9012345678a1b2c3"
VIEW = "/studio/shop/tasks/gift-note/explainer/"


def stat(path: str, minutes: int) -> Stat:
    """The file `path`, written `minutes` before the page's minute."""
    return Stat(path=path, size=100, changed=NOW - timedelta(minutes=minutes))


def merge_page(tip: str, minutes: int) -> Stat:
    """The merge page of `tip`, written `minutes` before the page's minute."""
    return stat(f"explainer/{tip}/explainer.html", minutes)


def card(seen: Seen) -> Explainers:
    """The card Explainers of the Overview of the task `seen`."""
    shown = panel(world(seen), "gift-note", "overview").overview
    assert shown is not None
    found = shown.explainers
    assert not isinstance(found, tuple), "the Overview lists every page, none current"
    assert found is not None
    return found


def merged(head: str) -> Landing:
    """A landing that merged the tip `head`, by the merge commit `MERGE_COMMIT`."""
    return Landing(
        merged=Merged(
            by="merger",
            via="server",
            commit=MERGE_COMMIT,
            merged_head=head,
            parent=BASE,
            destination="main",
            base_merged=BASE,
            at=NOW,
        )
    )


def changed_ask(page: str) -> Ask:
    """The ask that waits for the owner's Yes or No on a change of criterion 1, with its
    explainer page `page`."""
    question = Question(
        number=1, block="question", prompt="Before: A. After: B. Yes or No?"
    )
    return Ask(
        id="a1",
        kind="line",
        path="asks/a1.md",
        digest="d",
        title="Criterion 1",
        thread="lem gift-note",
        idempotency_key="k1",
        asked=NOW - timedelta(minutes=40),
        questions=(question,),
        change=1,
        explainer=page,
    )


def test_criterion_4_the_overview_shows_the_newest_page_and_folds_the_others_newest_first() -> (
    None
):
    stats = (
        stat("explainer/interview-1.html", 50),
        stat("explainer/criteria-1.html", 40),
        stat("explainer/question-1.html", 30),
        stat("explainer/breaker-1.html", 20),
        stat("explainer/plan-1.html", 10),
        merge_page(TIP, 5),
        stat(f"explainer/{TIP}/explainer.json", 5),
        stat("explainer/notes.html", 1),
        stat("explainer/.old/explainer.html", 1),
        stat("explainer-draft/a1b2c3d.html", 1),
        stat("criteria.md", 1),
    )
    titles = (
        ("explainer/criteria-1.html", "The criteria of gift-note-in-export"),
        (f"explainer/{TIP}/explainer.html", "PR #42 · The gift note in the export"),
    )
    shown = card(replace(task(), stats=stats, titles=titles))
    current = shown.current
    assert (current.title, current.kind, current.href, current.commit) == (
        "PR #42 · The gift note in the export",
        "merge",
        f"{VIEW}{TIP}/explainer.html",
        TIP[:9],
    )
    assert shown.label is None
    assert [(one.title, one.kind, one.href, one.commit) for one in shown.earlier] == [
        ("plan-1.html", "plan", f"{VIEW}plan-1.html", None),
        ("breaker-1.html", "safety stop", f"{VIEW}breaker-1.html", None),
        ("question-1.html", "question", f"{VIEW}question-1.html", None),
        (
            "The criteria of gift-note-in-export",
            "criteria",
            f"{VIEW}criteria-1.html",
            None,
        ),
        ("interview-1.html", "interview", f"{VIEW}interview-1.html", None),
    ]


def test_criterion_1_a_landed_task_shows_the_page_of_the_tip_it_merged() -> None:
    stats = (
        stat("explainer/criteria-1.html", 50),
        merge_page(TIP, 30),
        merge_page(LATER, 5),
    )
    seen = replace(task(status="landed"), stats=stats)
    landed = replace(seen, record=replace(seen.record, landing=merged(TIP)))
    shown = card(landed)
    assert shown.current.href == f"{VIEW}{TIP}/explainer.html"
    assert [one.href for one in shown.earlier] == [
        f"{VIEW}{LATER}/explainer.html",
        f"{VIEW}criteria-1.html",
    ]
    no_page = replace(seen, record=replace(seen.record, landing=merged(BASE)))
    assert card(no_page).current.href == f"{VIEW}{LATER}/explainer.html"


def test_criterion_2_the_page_of_a_decision_that_waits_for_the_owner_is_the_one_shown() -> (
    None
):
    stats = (stat("explainer/criteria-2.html", 40), merge_page(TIP, 5))
    seen = replace(task(asks=(changed_ask("criteria-2.html"),)), stats=stats)
    shown = card(seen)
    assert (shown.current.href, shown.current.kind) == (
        f"{VIEW}criteria-2.html",
        "changed criterion",
    )
    assert [one.href for one in shown.earlier] == [f"{VIEW}{TIP}/explainer.html"]
