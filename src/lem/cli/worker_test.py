"""When a worker cannot join the queue, the task's session takes the place. Only the
test enters the sandbox. Its writes stay in the task's worktree or the copy under test.
The working directory selects that copy. The repository option selects the queue's
repository and the serial lock, as it does on the worker's own call.
"""

import os
import shutil
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

import click

from lem.adapters import seat_profile
from lem.app.tasks import probes_gone
from lem.kernel.errors import Refusal
from lem.store import places

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping

OPTION = click.Option(
    ["--for-worker"],
    metavar="SLUG",
    help="Run a worker's refused check in its task's worktree with the Codex sandbox.",
)


def test_root(folder: Path, slug: str) -> Path:
    """Only the task's own tree, a probe of it or the tester's break copy."""
    workspace = places.workspace(folder)
    task = places.task_folder(workspace.state, slug)
    root = places.top_of(Path.cwd())
    parent = probes_gone.folder(workspace)
    if root == task / "break-copy":
        return root
    if root.parent == parent and (
        root.name == slug or probes_gone.number(slug, root.name) is not None
    ):
        return root
    raise Refusal(
        "worker-folder",
        f"{root} is outside the work of task {slug} in {workspace.checkout}",
        "run the test from the task's worktree or its test copy",
    )


@contextmanager
def environment(folder: Path, slug: str | None) -> Iterator[Mapping[str, str]]:
    """Give the test a private temporary directory and the worker's sandbox. A worker
    inside an existing sandbox cannot hand a command to itself."""
    if slug is None:
        yield os.environ
        return
    if os.environ.get("LEM_TASK", slug) != slug:
        raise Refusal(
            "worker-task",
            f"this session does not carry {slug}",
            "give the test to the session of its own task",
        )
    if os.environ.get(seat_profile.SANDBOX) or not shutil.which("codex"):
        raise Refusal(
            "worker-sandbox",
            "the session cannot start the Codex sandbox for the worker's test",
            "report the blocked test to the task's session with its command and folder. "
            "If the session has no Codex sandbox, leave the test blocked",
        )
    root = test_root(folder, slug)
    with TemporaryDirectory(prefix="lem-test-") as scratch:
        yield {
            **os.environ,
            "TMPDIR": scratch,
            "LEM_TASK": slug,
            "GIT_ALLOW_PROTOCOL": "",
            seat_profile.ENV: seat_profile.writable_paths((str(root),)),
        }
