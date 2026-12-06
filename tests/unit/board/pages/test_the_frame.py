"""The frame around every view, as the board draws it (task board-quirks-copy-mark-and-spacing,
criteria 4, 6, 7 and 8): the shell takes the sidebar's width that the cookie keeps, the count on
an icon of the folded rail says `99+` above 99, Lem's release stands in the footer and no longer
at the sidebar's foot, and the sidebar's repository hover still names the base the tasks land on.

On 0.4.25 the owner saw "73" on the rail's backlog icon, "Lem 0.4.25" under the sidebar's
switcher, and a sidebar of a fixed 252 px."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from fixtures.board import columns, frame
from lem.board.inputs.page import Page
from lem.board.inputs.sidebar import Flag
from lem.board.pages import render
from lem.board.views.frame.page import Beside
from lem.board.views.frame.page import frame as framed
from lem.kernel import release
from unit.board.pages.markup import Parsed
from unit.board.views import small

if TYPE_CHECKING:
    from lem.board.inputs.page import Frame
    from unit.board.pages.markup import Node

BACKLOG = "backlog"
# A count on a rail icon, and the words its badge says.
COUNTS = ((8, "8"), (73, "73"), (99, "99"), (100, "99+"), (120, "99+"))


def drawn(made: Frame) -> Node:
    """The afternoon's page Tasks in the frame `made`, as the board draws it."""
    page = Page(frame=made, tasks=columns.TASKS)
    return Parsed(render.section("page.html", page)).root


def counted(count: int) -> Frame:
    """The afternoon's frame with `count` backlog items and `count` tasks stopped."""
    sidebar = frame.SIDEBAR
    views = tuple(
        replace(view, count=count) if view.key == BACKLOG else view
        for view in sidebar.views
    )
    stopped = Flag(kind="bad", look="bad", title="Tasks stopped", count=count)
    return replace(
        frame.FRAME,
        sidebar=replace(sidebar, views=views, flags=(*sidebar.flags, stopped)),
    )


def test_a_count_on_a_rail_icon_says_99_plus_above_99() -> None:
    """Criterion 6: the backlog icon with 73 items shows "73", with 120 "99+"; the row of the
    unfolded sidebar keeps the whole count."""
    for count, said in COUNTS:
        root = drawn(counted(count))
        rail = root.one(id_="rail")
        icon = next(
            one
            for one in rail.all(cls="rbtn")
            if (one.attrs.get("href") or "").endswith(f"/{BACKLOG}")
        )
        assert icon.one(tag="em").words() == said, count
        assert rail.one(cls="bad").one(tag="em").words() == said, count
        row = root.one(id_=f"view-{BACKLOG}")
        assert row.one(tag="em").words() == str(count)


def test_the_footer_names_the_release_of_lem_and_the_sidebar_does_not() -> None:
    """Criterion 7: "Lem 0.4.25" stands in the footer, after the live sign and before its
    details, which take their own line on a phone; the sidebar names no release."""
    root = drawn(frame.FRAME)
    status = root.one(id_="status")
    version = status.one(cls="st-version")
    assert version.words() == f"Lem {release.running()}"
    order = [
        (kid.attrs.get("class") or "").split()[0]
        for kid in status.children
        if not isinstance(kid, str) and kid.attrs.get("class")
    ]
    assert order == ["st-facts", "st-live", "st-version", "st-details"]
    side = root.one(id_="side")
    assert not root.all(id_="side-version")
    assert "Lem 0." not in side.words()


def test_the_shell_takes_the_sidebars_width_that_the_cookie_keeps() -> None:
    """Criterion 4: the server draws the owner's width on the shell, so the first paint and a
    morph keep it; with none stored, the stylesheet's 200 px stands."""
    plain = drawn(frame.FRAME).one(id_="shell")
    assert "style" not in plain.attrs
    viewer = replace(frame.FRAME.viewer, side_width=280)
    shell = drawn(replace(frame.FRAME, viewer=viewer)).one(id_="shell")
    assert shell.attrs["style"] == "--sw: 280px"


def test_the_sidebars_repository_hover_names_the_base_and_the_bar_does_not() -> None:
    """Criterion 8: the Tasks header shows "Tasks" and the search button; the hover of the
    sidebar's repository still says where the tasks land. The frame is the one the board builds
    for a world of the repository `shop` whose base is `main`, so both halves read the words the
    owner sees, not a fixture's."""
    root = drawn(framed(small.world(), Beside()))
    bar = root.one(id_="bar")
    assert bar.words() == "Tasks"
    assert not bar.all(cls="bar-base")
    assert bar.one(cls="bar-search").attrs["aria-label"] == "Search"
    assert root.one(cls="b-repo").attrs["title"] == "shop · tasks land on main"
