"""The `Terminal` port on agterm, through its command `agtermctl` (the design's part 4).

A session Lem opens is made with `--no-select`, so it never takes the focus, and goes after the
last session of its workspace in the one `session new` (`--after` that session, whose workspace
it takes; agterm refuses `--after` beside `--workspace`, so an empty workspace is named alone),
so the one the owner keeps first stays first and nothing more is asked of agterm between a
session's making and its record. Its command
runs in the owner's login shell, so that his PATH finds the agent. A workspace not named is
agterm's own choice: the use case names one (`app/sessions/placing.py`). A page is shown as a
companion of the session or in its overlay, never by selecting it; only the owner's own act
selects a session; a page the owner answers in the overlay is `agterm_pages`'s, and a program
opened hidden in it `agterm_programs`'s.
"""

import json
from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters.agterm_ctl import TOOL, login_line, said
from lem.adapters.agterm_programs import AgtermPrograms
from lem.adapters.agterm_sessions import SESSION, TARGET, WINDOW
from lem.ports.faults import Unanswered

if TYPE_CHECKING:
    from lem.ports.place import Place
    from lem.ports.terminal import Opening, ShowMode

# The flags of `session overlay open` for each way the port shows a page: a page companion
# beside the session, its overlay, or an overlay whose page may leave the site it opened.
SHOWN = (
    ("companion", ("--companion",)),
    ("overlay", ()),
    ("browser", ("--browse", "--navigation")),
)
# The scheme of a page that is a local file: agterm shows it with `--html`, and takes `--url` for an
# http or https address only (`--url must be an absolute http or https URL`, lem.log of
# 2026-11-27).
LOCAL_SCHEME = "file:"
# The session a command runs in, as agterm names it in each pane's environment: its own name,
# then its older one.
CALLERS = ("AGTERM_SESSION_ID", "AGT_SESSION_ID")


class AgtermTerminal(AgtermPrograms):
    """The whole port, and the looks beside it."""

    def open(self, opening: Opening) -> str:
        """Open the session with no focus, after the last one of its workspace; its id."""
        made = said(
            self.environ,
            SESSION,
            "new",
            *self.place_of(opening),
            "--cwd",
            opening.cwd,
            "--name",
            opening.name,
            "--no-select",
            "--command",
            login_line(opening.command),
            "--json",
        )
        return made_id(made, "session new")

    def place_of(self, opening: Opening) -> tuple[str, ...]:
        """Where the new session goes: beside its parent, else after the last session of the
        workspace named, else where agterm puts a new one."""
        if opening.companion_of is not None:
            return ("--parent", self.node(opening.companion_of).id)
        space = opening.workspace
        if space is None:
            return ()
        ids = [node.id for node in self.nodes() if node.workspace == space]
        return ("--after", ids[-1]) if ids else ("--workspace", space)

    def show(self, session: str, url: str, mode: ShowMode) -> None:
        """Show the page at `url` for the session, with no change of what the owner looks at."""
        target = self.node(session).id
        flags = dict(SHOWN)[mode]
        said(
            self.environ,
            SESSION,
            "overlay",
            "open",
            *page_words(url),
            "--js",
            *flags,
            TARGET,
            target,
        )

    def select(self, session: str) -> None:
        """Select the session, in the command's window, else in the open window of this Mac
        that holds it, which the call names and then raises, since agterm's `session select`
        only selects the session in its window and raises none: the owner's own act only."""
        node, window = self.located(session)
        if window is None:
            said(self.environ, SESSION, "select", TARGET, node.id)
            return
        said(
            self.environ,
            SESSION,
            "select",
            TARGET,
            node.id,
            WINDOW,
            window,
            window=False,
        )
        said(self.environ, "window", "select", window, window=False)

    def here(self) -> str | None:
        """The session the command runs in, from its pane's environment; None outside agterm."""
        named = (self.environ.get(name, "") for name in CALLERS)
        return next((one for one in named if one), None)


def page_words(url: str) -> tuple[str, ...]:
    """The words of `session overlay open` that name the page at `url`: a local file by its
    path, with read access to its folder, so that it reads the `lem.css` and `lem.js` beside
    it; any other page, the board server's, by its address, with agterm's saved store of
    cookies, so that the board's folded columns outlive a relaunch of agterm."""
    if not url.startswith(LOCAL_SCHEME):
        return ("--url", url, "--persistent")
    page = Path.from_uri(url)
    return ("--html", str(page), "--cwd", str(page.parent))


def made_id(printed: str, call: str) -> str:
    """The id of the session `call` made, from its `--json` answer."""
    try:
        return str(json.loads(printed)["result"]["id"])
    except (ValueError, KeyError, TypeError) as error:
        raise Unanswered(TOOL, f"{call} printed no session id ({error})") from error


def bind(place: Place) -> AgtermTerminal:
    """The terminal of the place's environment."""
    return AgtermTerminal(place.environ)
