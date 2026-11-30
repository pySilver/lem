"""The owner's acts from the board (`surfaces.md` B): a new task, a reviewer item's drop, the jump
to a session, and on a task the approval of its merge, a session, an answer, and the Seen of
what the merge agent merged.

The new task's form posts to `/start`, as the board's page has it (`board/inputs`), and to
`/tasks`, as the design names it. The park and the yes to the criteria are answers of
`.../answer` (option `park`, and `yes` to the criteria's question), not addresses of their own.
Each route runs through `acting.renewed`, so the page an act leads to draws what it wrote.
"""

from functools import partial

from starlette.routing import Route

from lem.board.acts import acting, answer, backlog, jump, merge, seen, session, start

WORKSPACE = "/{host}/{workspace}"
TASK = f"{WORKSPACE}/tasks/{{slug}}"
POST = ("POST",)


def act(path: str, endpoint: acting.Endpoint) -> Route:
    """The route of one act, which reads its workspace's kept board again before it answers."""
    return Route(path, partial(acting.renewed, act=endpoint), methods=POST)


ROUTES = (
    act(f"{WORKSPACE}/start", start.endpoint),
    act(f"{WORKSPACE}/tasks", start.endpoint),
    act(f"{WORKSPACE}/backlog/drop", backlog.endpoint),
    act(f"{WORKSPACE}/agterm/{{session}}", jump.endpoint),
    act(f"{TASK}/merge", merge.endpoint),
    act(f"{TASK}/session", session.endpoint),
    act(f"{TASK}/answer", answer.endpoint),
    act(f"{TASK}/seen", seen.endpoint),
)
