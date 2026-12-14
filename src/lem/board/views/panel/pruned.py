"""A task whose journal became one summary (`board_task.summary_card`, `files_line` and
`went_tab` on `main`): the Overview's card of earlier events, below its Explainers and Images
cards, says so, what the summary keeps, what went with the events and what the folder holds now;
each tab whose detail went says so in one line.

What went of the criteria follows what the record holds now (`store/retention/rules.py`,
`cleared`): with an approval on record, the approved criteria and their recorded changes stayed
and show on the tab Criteria and decisions; with a kept draft, `criteria.md`, and no approval,
none were approved and the draft shows on the map of the tab Artifacts; with neither, a task an
earlier release cut, the criteria went with the rest."""

from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

from lem.board.inputs.names import plural, task_href
from lem.board.inputs.parts import Link
from lem.board.inputs.task.overview import Pruned, Went
from lem.board.views.panel.folder_line import files_line
from lem.board.views.panel.kept import kept
from lem.records.decisions import CriterionChanged
from lem.records.journal.task import Summary

if TYPE_CHECKING:
    from lem.board.views.standing import Standing
    from lem.board.views.world import Seen, World

type Held = Literal["approved", "changed", "draft", "neither"]

# What went with the events of a summarized task, by the tab that showed it; the criteria's
# line is `CRITERIA`'s, by what the record holds now.
WENT = MappingProxyType(
    {
        "checks": "Its runs of the checks, its review rounds and the proposal’s reasons",
        "timeline": "Its timeline and its events",
    }
)
# What went of the criteria with the events, and what stayed of them and where it shows, by what
# the record holds now: nothing of them stayed in a record that an earlier release cut.
CRITERIA = MappingProxyType(
    {
        "approved": (
            "The personas’ read, its grilling and its decisions",
            "Its approved criteria stayed, and Criteria and decisions shows them.",
        ),
        "changed": (
            "The personas’ read, its grilling and its other decisions",
            (
                "Its approved criteria stayed with the changes recorded after their "
                "approval, and Criteria and decisions shows them."
            ),
        ),
        "draft": (
            "The personas’ read, its grilling and its decisions",
            (
                "No criteria of it were approved; the draft of its criteria stayed, and "
                "Artifacts shows it."
            ),
        ),
        "neither": (
            "Its acceptance criteria, the personas’ read and its decisions",
            "",
        ),
    }
)
DRAFT = "criteria.md"


def lowered(said: str) -> str:
    """A line with its first letter small, to stand in a sentence."""
    return said[:1].lower() + said[1:]


def summary_of(seen: Seen) -> Summary | None:
    """The summary the task's journal became, or None."""
    return next((one for one in seen.record.journal if isinstance(one, Summary)), None)


def held_of(seen: Seen) -> Held:
    """What the record holds of the criteria now: an approval, with or without a change
    recorded after it; a kept draft and no approval; or neither."""
    task = seen.record.task
    if task.criteria.approvals:
        changes = any(isinstance(one, CriterionChanged) for one in task.decisions)
        return "changed" if changes else "approved"
    return "draft" if DRAFT in seen.files else "neither"


def went_of(seen: Seen, tab: str) -> str:
    """What went with the events from the tab `tab`, as the record holds it now."""
    if tab == "criteria":
        gone, _shown = CRITERIA[held_of(seen)]
        return gone
    return WENT[tab]


def shown_of(seen: Seen) -> str:
    """The sentence on what stayed of the criteria and where it shows, with its space after,
    or nothing when nothing of them stayed."""
    _gone, shown = CRITERIA[held_of(seen)]
    return f"{shown} " if shown else ""


def gone_of(seen: Seen) -> str:
    """What went with the events, from every tab, as one sentence."""
    lines = [went_of(seen, tab) for tab in ("criteria", *WENT)]
    gone = "; ".join(map(lowered, lines))
    return f"{gone}. {shown_of(seen)}".rstrip()


def pruned(
    world: World, seen: Seen, standing: Standing, keep_days: int | None
) -> Pruned | None:
    """The Overview's card of earlier events of a summarized task, or None for any other."""
    summary = summary_of(seen)
    if summary is None:
        return None
    facts = "; ".join(kept(world, seen, standing))
    return Pruned(
        events=plural(summary.entries, "event"),
        kept=f"{facts}.",
        went=gone_of(seen),
        files=files_line(seen, keep_days),
        artifacts=artifacts_link(world, seen.record.task.slug),
    )


def went(world: World, seen: Seen, tab: str) -> Went:
    """The one line of a tab of a summarized task whose detail went with its events."""
    shown = shown_of(seen) if tab == "criteria" else ""
    said = (
        f"{went_of(seen, tab)} went with its events: they became one summary, as nothing of "
        f"the task happened for state.keep_days days after its end. {shown}The Overview "
        "shows what the summary keeps and what its folder holds, and Artifacts shows the "
        "files that are there."
    )
    link = artifacts_link(world, seen.record.task.slug)
    return Went(id=f"went-{tab}", said=said, artifacts=link)


def artifacts_link(world: World, slug: str) -> Link:
    """The link to the tab Artifacts."""
    return Link(
        href=task_href(world.viewer.base, slug, "artifacts", world.viewer.view),
        label="Artifacts",
        title="Open the tab Artifacts · key 5",
        icon="folder",
        frame=True,
    )
