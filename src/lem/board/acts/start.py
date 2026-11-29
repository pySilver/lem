"""`POST /HOST/WORKSPACE/start`: a new task on the owner's word from the board, from his words (the
New task overlay's form, `words`, with up to ten images) or from a backlog item ("Start a task",
`item`, its path from the main checkout) (`serve.act_start` on `main`; `surfaces.md` B).

The task is `lem task open SLUG --ask ASK`, with his words, or the item's path, as its ask, and
its session `lem session open SLUG --why new`, with no focus. The workspace's claim lock holds
the scan of every record with the new one (`app/tasks/open.py`), so an item two starts name
gets one task. An item a task holds leads back to that task.

The act reads its form by the request's content type: the overlay posts `multipart/form-data`
(`images.py`), the backlog's "Start a task" an encoded form (`given.py`). The images reach the
disk whole before the record that names them, and the task's folder before its session opens
(`staging.py`). Every answer goes through `answered`: the task's page over the view the form
names (`in`), or that view with the overlay open (`new=open`) for a refused start, which keeps
the owner's words and images in the overlay (`tools/board-kit/controllers/newtask.js`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace
from starlette.concurrency import run_in_threadpool

from lem.app.sessions import here, opening
from lem.app.tasks import open as opened
from lem.board.acts import acting, back, images, noting, plugin, staging, starting
from lem.board.acts.asked import Asked, refused
from lem.board.acts.notes import Note
from lem.kernel.errors import Fault, Refusal
from lem.store import tasks

if TYPE_CHECKING:
    from starlette.requests import Request
    from starlette.responses import Response

ACT = "start"


def session_said(asked: Asked, slug: str) -> str:
    """Open the new task's session, and say so."""
    try:
        made = opening.open_session(
            here.bound(asked.checkout), slug, "new", None, asked.now
        )
    except (Refusal, Fault) as error:
        return f"The task {slug} is on record, and its session did not open: {error}."
    return (
        f"Lem opened the session {made.name} in agterm, at the end of its workspace. "
        "Its agent reads the ask, and takes its type and its track."
    )


def task_of(asked: Asked, start: staging.Staged) -> tuple[opened.Opened, str]:
    """Open the task the form names, with its journal entry in the first record, and give a
    new task the start's images; the open, and the line of the images that did not reach
    its folder."""
    given = starting.opening_of(asked, tasks.every(asked.state), start.line)
    plugin.checked(asked.checkout)
    entry = noting.act_of(ACT, asked.asker, asked.now)
    made = opened.opened(asked.checkout, replace(given, owner_act=entry))
    lost = staging.linked(start, made.folder) if made.made else ""
    return made, lost


def started(asked: Asked, start: staging.Staged = staging.NONE) -> Note:
    """Open the task and its session, and the note, which names the task once it is on
    record; the start's folder of images goes before the session opens, whatever came."""
    try:
        made, lost = task_of(asked, start)
    except Refusal as refusal:
        return refused(ACT, None, refusal)
    finally:
        staging.dropped(start)
    slug = made.slug
    if made.made:
        said = lost + session_said(asked, slug)
    elif asked.given.path:
        said = f"This item has a task already: {slug}, {made.status}."
    else:
        said = f"The task {slug} is on record already."
    return Note(task=slug, act=ACT, state="done", said=said)


async def noted(asked: Asked, posted: images.Posted) -> Note:
    """The note of a start from the overlay: its form's checks and its images staged, its
    form closed, then the task."""
    try:
        start = await run_in_threadpool(staging.staged, asked.state, posted.images())
    except Refusal as refusal:
        return refused(ACT, None, refusal)
    finally:
        await posted.close()
    return await run_in_threadpool(started, asked, start)


async def with_images(request: Request) -> Response:
    """Start the task of the overlay's form, which may carry images."""
    asked = acting.checked(request)
    if not isinstance(asked, Asked):
        return asked
    try:
        posted = await images.form_of(request)
    except Refusal as refusal:
        return answered(request, asked, refused(ACT, None, refusal))
    ready = asked.taking(posted.given)
    note = await noted(ready, posted)
    return answered(request, ready, note)


def answered(request: Request, asked: Asked, note: Note) -> Response:
    """The task's page with the note, over the view the form names; a refused start goes
    back to that view with the New task overlay open (Tasks, the workspace's root, has no
    name there), or to the backlog for a start of a backlog item. A form the parser could not
    read names no view, and goes back to Tasks."""
    given = asked.given
    if note.task is not None:
        return back.to_task(request, note.task, note, given)
    if given.path:
        return back.to_view(request, "backlog", note)
    view = given.under if given.under in back.VIEWS else ""
    return back.to_view(request, view, note, overlay=True)


async def endpoint(request: Request) -> Response:
    """Start the task, then its page with the note; a refused start goes back to the
    overlay or the backlog."""
    if images.posted(request):
        return await with_images(request)
    asked = await acting.asked_of(request)
    if not isinstance(asked, Asked):
        return asked
    note = await run_in_threadpool(started, asked)
    return answered(request, asked, note)
