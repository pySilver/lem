"""The list Explainers on a task's Overview (criteria 7 and 10 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`): every explainer page of the task's
`explainer/` folder, an approval's `KIND-N.html` and a merge's `TIP/explainer.html` of Lem 0.4.26
too, newest first, each with its `<title>` and what it is for, linked to its view over the board."""

from datetime import timedelta
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.board.views.facts import Stat
from lem.board.views.panel.panel import panel
from unit.board.views.small import NOW, task, world

if TYPE_CHECKING:
    from lem.board.inputs.explainer import Explainer
    from lem.board.views.world import Seen

TIP = "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678"
VIEW = "/studio/shop/tasks/gift-note/explainer/"


def stat(path: str, minutes: int) -> Stat:
    """The file `path`, written `minutes` before the page's minute."""
    return Stat(path=path, size=100, changed=NOW - timedelta(minutes=minutes))


def listed(seen: Seen) -> tuple[Explainer, ...]:
    """The list Explainers of the Overview of the task `seen`."""
    shown = panel(world(seen), "gift-note", "overview").overview
    assert shown is not None
    return shown.explainers


def test_criterion_7_the_overview_lists_each_explainer_newest_first_with_its_title_and_kind() -> (
    None
):
    stats = (
        stat("explainer/interview-1.html", 50),
        stat("explainer/criteria-1.html", 40),
        stat("explainer/question-1.html", 30),
        stat("explainer/breaker-1.html", 20),
        stat("explainer/plan-1.html", 10),
        stat(f"explainer/{TIP}/explainer.html", 5),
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
    seen = replace(task(), stats=stats, titles=titles)
    assert [(one.title, one.kind, one.href) for one in listed(seen)] == [
        (
            "PR #42 · The gift note in the export",
            "merge",
            f"{VIEW}{TIP}/explainer.html",
        ),
        ("plan-1.html", "plan", f"{VIEW}plan-1.html"),
        ("breaker-1.html", "safety stop", f"{VIEW}breaker-1.html"),
        ("question-1.html", "question", f"{VIEW}question-1.html"),
        (
            "The criteria of gift-note-in-export",
            "criteria",
            f"{VIEW}criteria-1.html",
        ),
        ("interview-1.html", "interview", f"{VIEW}interview-1.html"),
    ]
