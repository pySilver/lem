"""When a worker cannot join the queue, the task's session takes the place. Only the
test enters the sandbox. Its writes stay in the task's worktree or the copy under test.
The working directory selects that copy. The repository option selects the queue's
repository and the serial lock, as it does on the worker's own call.
"""

import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

import click

from lem.adapters import seat_profile, test_sandbox, tool_versions
from lem.app.tasks import probes_gone
from lem.hooks import probe
from lem.kernel.errors import Refusal
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Generator, Mapping, Sequence

OPTION = click.Option(
    ["--for-worker"],
    metavar="SLUG",
    help="Run a worker's refused check in its task's worktree in a sandbox.",
)


def test_root(workspace: places.Workspace, slug: str) -> Path:
    """Only the task's own tree, a probe of it or the tester's break copy."""
    task = places.task_folder(workspace.state, slug)
    root = places.top_of(Path.cwd())
    tree = probes_gone.folder(workspace) / slug
    # A tester started on 0.4.37 still uses break-copy. Drop it after the release pair.
    if root in {tree, task / "break-copy"}:
        return root
    if probe.detached(str(tree), root.name) == str(root):
        return root
    raise Refusal(
        "worker-folder",
        f"{root} is outside the work of task {slug} in {workspace.checkout}",
        "run the test from the task's worktree or its test copy",
    )


@contextmanager
def environment(
    folder: Path, slug: str | None, command: Sequence[str]
) -> Generator[Mapping[str, str]]:
    """Give the test a private temporary directory, the worker's sandbox and a PATH that
    names the version each manager gives its words (`tool_versions`), asked before the wait.
    A worker inside an existing sandbox cannot hand a command to itself."""
    if (
        slug is None
        and os.environ.get(seat_profile.ENV)
        and not os.environ.get(seat_profile.SANDBOX)
    ):
        slug = os.environ.get("LEM_TASK")
        if not slug:
            raise Refusal(
                "worker-task",
                "the worker has no task",
                "restart it from the task session",
            )
    if slug is None:
        yield os.environ
        return
    if os.environ.get("LEM_TASK", slug) != slug:
        raise Refusal(
            "worker-task",
            f"this session does not carry {slug}",
            "give the test to the session of its own task",
        )
    test_sandbox.require(nested=bool(os.environ.get(seat_profile.SANDBOX)))
    workspace = places.workspace(folder)
    root = test_root(workspace, slug)
    search = tool_versions.search_path(command, os.environ, Path.cwd(), root)
    with TemporaryDirectory(prefix="lem-test-") as scratch:
        yield {
            **os.environ,
            "PATH": search,
            "TMPDIR": scratch,
            "LEM_TASK": slug,
            "GIT_ALLOW_PROTOCOL": "",
            test_sandbox.ROOT: str(root),
            test_sandbox.COMMON: str(workspace.checkout / ".git"),
            seat_profile.ENV: seat_profile.writable_paths((str(root),)),
        }
