"""The owner's acts in a task's header (`board_task.head_acts` on `main`): the jump to the
task's session while it lives on this Mac, `Open a session` while the board offers one, and the
way to the merge's confirm step while it offers the merge. The header is the one place of each in
the panel."""

from typing import TYPE_CHECKING

from lem.board.inputs.names import task_href
from lem.board.inputs.parts import Link
from lem.board.inputs.task.head import HeadActs
from lem.board.views import offers
from lem.board.views.panel import opening, ways
from lem.board.views.panel.common import pull_of

if TYPE_CHECKING:
    from lem.board.views.world import Seen, World


def head_acts(world: World, seen: Seen, *, acting: bool) -> HeadActs | None:
    """The jump to the task's live session on a page for this Mac; where the page may act and
    is no step of an act (`acting`), `Open a session` while the board offers one, and the way to
    the merge's confirm step while it offers the merge; None with none of them."""
    jump = ways.jump_of(world, seen)
    if not acting or not world.viewer.may_act:
        return HeadActs(jump=jump) if jump else None
    session = opening.session_form(world, seen) if opening.opens(world, seen) else None
    if seen.record.task.slug in world.running:
        return HeadActs(jump=jump, session=session, merging=True)
    offered = offers.merge_offered(seen, conflicts=world.forge.conflicts)
    merge = merge_link(world, seen) if offered else None
    if jump is None and session is None and merge is None:
        return None
    return HeadActs(jump=jump, session=session, merge=merge)


def merge_link(world: World, seen: Seen) -> Link:
    """The link to the merge's confirm step, `Merge #44…`."""
    record = seen.record
    pull = pull_of(record)
    label = f"Merge #{pull.number}…" if pull else "Merge…"
    under = world.viewer.view
    href = f"{task_href(world.viewer.base, record.task.slug)}/merge"
    if under != "tasks":
        href = f"{href}?in={under}"
    return Link(
        href=href, label=label, icon="code-pull-request", press="risk", frame=True
    )
