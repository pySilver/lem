"""The view Tasks (`board_pages.kanban` and `task_card` on `main`): the tasks in four columns by
who acts, each with the line under its name of what its tasks do now (`column_line`), whether a
part of that line or of its cards is in the owner's amber, which a folded column's head signs,
and a card for each task with its line, its time and its chips, and Done's way to the older ended
tasks it has no card for. A parked task has no card: Waits for you lists it apart. An empty
Waits for you links to the waits view while the sidebar counts a wait it has no card for."""

from types import MappingProxyType
from typing import TYPE_CHECKING, NamedTuple

from msgspec.structs import replace

from lem.board.inputs import names
from lem.board.inputs.parts import Link
from lem.board.inputs.tasks import Column, Tasks
from lem.board.views import cards, column_line, kanban_order, owed, standing
from lem.board.views.frame import views

if TYPE_CHECKING:
    from lem.board.inputs.text import Look
    from lem.board.views.world import Seen, World
    from lem.model.owner.looks import Rows

    # A task with where it stands.
    type Placed = tuple[Seen, standing.Standing]


class Spec(NamedTuple):
    """A column with no card: its key, look, title, and words when empty."""

    key: str
    look: Look
    title: str
    empty: str


COLUMNS = (
    Spec("you", "you", "Waits for you", "Nothing waits for you"),
    Spec("build", "lead", "Building", "No task builds"),
    Spec("checks", "gate", "Checks and review", "No branch is checked or reviewed"),
    Spec("done", "done", "Done", "Nothing landed yet"),
)
TITLES = MappingProxyType({spec.key: spec.title for spec in COLUMNS})
DONE = "done"
YOURS = "you"
# The empty words of Waits for you while the sidebar counts a wait that stands in no column.
ELSEWHERE = "No task needs your step here"


def tasks(world: World) -> Tasks:
    """The four columns of the world's tasks, from the rows of what waits read once."""
    rows = owed.rows(world)
    placed = placed_of(world, rows)
    waits = len(owed.stacks(world)) + len(world.lines)
    columns = (column(world, spec, placed, rows) for spec in COLUMNS)
    return Tasks(columns=tuple(emptied(world, made, waits) for made in columns))


def emptied(world: World, made: Column, waits: int) -> Column:
    """The column, whose empty words in Waits for you say that nothing waits only when the
    sidebar's count of `waits` (`counted.Counted.waits`) is none; else they say that no task
    here needs his step, beside the link to the waits view that lists the ones counted."""
    if made.key != YOURS or made.cards or not waits:
        return made
    base = world.viewer.base
    link = Link(
        href=f"{base}/{views.WAITS}",
        label="See all waits",
        title="Open the waits of this workspace",
        icon="inbox",
    )
    return replace(made, empty=ELSEWHERE, waits=link)


def placed_of(world: World, rows: Rows) -> list[Placed]:
    """Every task with where it stands."""
    return [
        (seen, standing.standing(seen, owed.mine(rows, seen.record.task.slug)))
        for seen in world.tasks
    ]


def column(world: World, spec: Spec, placed: list[Placed], rows: Rows) -> Column:
    """One column with its line, its cards, and Done's way to the older ones."""
    mine = [pair for pair in placed if pair[1].column == spec.key]
    order = kanban_order.ordered(spec.key, mine)
    shown = order[: kanban_order.SHOWN] if spec.key == DONE else order
    return signed(
        Column(
            key=spec.key,
            look=spec.look,
            title=spec.title,
            empty=spec.empty,
            total=len(order),
            line=column_line.line(world, spec.key, [seen for seen, _ in mine]),
            folded=spec.key in world.viewer.folded,
            cards=tuple(
                cards.card(world, seen, where, TITLES[spec.key], rows)
                for seen, where in shown
            ),
            older=older_link(world, len(order) - len(shown)),
        )
    )


def signed(made: Column) -> Column:
    """The column, amber when a part of its line or a chip of one of its cards is in the
    owner's amber (`1 not green`, the chip `not green`), so that a fold does not hide it
    unsaid."""
    said = (part.look for part in made.line)
    chips = (chip.look for card in made.cards for chip in card.chips)
    return replace(made, amber=column_line.AMBER in (*said, *chips))


def older_link(world: World, count: int) -> Link | None:
    """Done's way to the ended tasks it has no card for."""
    if count <= 0:
        return None
    older = names.plural(count, "older one")
    shown = kanban_order.SHOWN
    title = (
        f"Done shows the {shown} tasks that ended last: open the list of the {older}"
    )
    base = world.viewer.base
    return Link(
        href=f"{base}/{DONE}", label=f"{count} older", title=title, icon="clock"
    )
