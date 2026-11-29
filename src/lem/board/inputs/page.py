"""A page of a workspace whole: its frame (the head, the bars, the sidebar, the search, the
New task overlay, the keys) and the one view and panel the address shows."""

from lem.board.inputs.activity import Activity
from lem.board.inputs.backlog import Backlog
from lem.board.inputs.layout import Head, Keys, Phonebar, Statusbar, Topbar, Viewer
from lem.board.inputs.new_task import NewTask
from lem.board.inputs.parts import Input, Note
from lem.board.inputs.search import Search
from lem.board.inputs.sidebar import Sidebar
from lem.board.inputs.task.panel import Panel
from lem.board.inputs.tasks import Older, Tasks
from lem.board.inputs.waits import Waits


class Frame(Input, frozen=True, kw_only=True):
    """What every page of a workspace has around its view: who asks, the head, the phone's
    bar, the sidebar, the bar above the view, the status bar, the search, the New task overlay
    (none where the page may not act), the view's keys, and whether its tasks are examples
    (`lem board --demo`)."""

    viewer: Viewer
    head: Head
    phonebar: Phonebar
    sidebar: Sidebar
    topbar: Topbar
    statusbar: Statusbar
    search: Search
    new_task: NewTask | None = None
    keys: Keys | None = None
    demo: bool = False


class Page(Input, frozen=True, kw_only=True):
    """A page of a workspace: its frame, the result of an act above the view, the one view of
    its address, and the panel of the task it opens. A native task page has the panel alone."""

    frame: Frame
    note: Note | None = None
    tasks: Tasks | None = None
    older: Older | None = None
    waits: Waits | None = None
    backlog: Backlog | None = None
    activity: Activity | None = None
    panel: Panel | None = None

    def __post_init__(self) -> None:
        views = (
            self.tasks,
            self.older,
            self.waits,
            self.backlog,
            self.activity,
        )
        count = sum(body is not None for body in views)
        if count == 0 and self.frame.viewer.native and self.panel is not None:
            return
        if count != 1:
            raise ValueError("the workspace page needs exactly one view")
        view = self.frame.viewer.view
        field = "older" if view == "done" else view
        if getattr(self, field) is None:
            raise ValueError("the workspace page body must match its view")
