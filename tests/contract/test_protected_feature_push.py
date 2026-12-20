"""Each of Lem's three pushes, the split's and the sync's of a feature and the landing's, reads
`branch.protected` of the main checkout just before git runs, on real git in a throwaway
repository (`docs/plans/2026-12-11-suite-git-acts-and-cleanup.md`, criterion 2). The owner
protects the feature's branch after the step read the settings: the push refuses with the code
`protected`, and origin's branch is where it was, or still not there for the split."""

from functools import partial
from typing import TYPE_CHECKING

import pytest

from fakes.records import MOMENT
from fakes.repo import RealRepo, run_git
from lem.app.landing import frame, propose_push, world
from lem.app.tasks import ports, split_branch, sync_frame, sync_push, where
from lem.kernel.errors import Refusal
from unit.task.spaces import SETTINGS, made, read, workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.store.places import Workspace

SLUG = "report-notes"
BRANCH = f"feature/{SLUG}"


def protect(checkout: Path) -> None:
    """The owner's commit of `protected = [BRANCH]` into the main checkout's settings."""
    path = checkout / ".lem/settings.toml"
    path.write_text(f'{SETTINGS}protected = ["{BRANCH}"]\n')
    run_git(checkout, "commit", "--quiet", "--all", "--message", "protect the feature")


def split_push(space: Workspace, tree: Path) -> Callable[[], object]:
    """The split's push of the feature's branch, which origin lacks."""
    return partial(split_branch.pushed, space, tree, BRANCH)


def sync_push_of(space: Workspace, tree: Path) -> Callable[[], object]:
    """The sync's push of the worktree's head, with a lease on origin's branch."""
    start = run_git(tree, "rev-parse", "origin/main")
    found = sync_push.Synced(
        task=SLUG,
        branch=BRANCH,
        base="main",
        base_commit=start,
        before=start,
        head=run_git(tree, "rev-parse", "HEAD"),
    )
    return partial(sync_push.pushed, sync_frame.opened(space, SLUG, MOMENT), found)


def landing_push(space: Workspace, tree: Path) -> Callable[[], object]:
    """The landing's push of the checked tip, with the world the step read before the owner
    protected the branch."""
    given = ports.bound(space)
    record = read(space, SLUG)
    gathered = world.origin(given, space, record, MOMENT)
    context = frame.Context(
        ports=given,
        workspace=space,
        record=record,
        world=world.in_worktree(given, tree, gathered),
    )
    return partial(
        propose_push.sent, context, run_git(tree, "rev-parse", "origin/main")
    )


PUSHES = {"split": split_push, "sync": sync_push_of, "landing": landing_push}


def refusal_of(push: Callable[[], object]) -> Refusal | None:
    """The refusal `push` raised, or None when it ran through."""
    try:
        push()
    except Refusal as refused:
        return refused
    return None


CASES = [
    pytest.param(push, cause, id=f"{push}-{cause}")
    for push in PUSHES
    for cause in ("protected", "commit", "text")
]


@pytest.mark.parametrize(
    ("row", "cause"),
    [
        *CASES,
        pytest.param("landing", "return", id="after-carriage-return"),
        pytest.param("landing", "binary", id="after-nul"),
        pytest.param("landing", "wide", id="utf-16"),
        pytest.param("landing", "attribute", id="git-hides-the-diff"),
    ],
)
def test_a_protected_branch_receives_no_push(
    tmp_path: Path, row: str, cause: str
) -> None:
    repo = RealRepo.init(tmp_path, {".lem/settings.toml": SETTINGS.encode()})
    space = workspace(repo.checkout)
    made(space, SLUG, branch=BRANCH)
    made(space, "a-part", part_of=SLUG)
    tree = where.worktree(space, SLUG)
    run_git(repo.checkout, "worktree", "add", "--quiet", "-b", BRANCH, str(tree))
    if row != "split":
        run_git(tree, "push", "--quiet", "origin", BRANCH)
    before = repo.head_of(BRANCH)
    private = ".claude/" + "projects/local-example/thread.jsonl"
    note = tree / "note"
    bodies = {
        "text": private.encode(),
        "return": f"progress\r{private}".encode(),
        "binary": b"\0" + private.encode(),
        "wide": private.encode("utf-16"),
        "attribute": private.encode(),
    }
    if cause == "attribute":
        (tree / ".gitattributes").write_text("note -diff\n")
        run_git(tree, "add", ".gitattributes")
    note.write_bytes(bodies.get(cause, b"public"))
    run_git(tree, "add", "note")
    run_git(tree, "commit", "-qm", private if cause == "commit" else "the notes")
    run_git(tree, "rm", "note")
    run_git(tree, "commit", "-qm", "drop the local note")
    push = PUSHES[row](space, tree)
    if cause == "protected":
        protect(repo.checkout)
    refused = refusal_of(push)
    assert repo.head_of(BRANCH) == before, f"the {row} pushed to the protected {BRANCH}"
    assert refused is not None, f"the {row} raised no refusal"
    if cause != "protected":
        assert refused.code == "private-text", refused.why
        assert private not in refused.why + refused.fix
        return
    assert refused.code == "protected", refused.why
    assert BRANCH in refused.why, refused.why
    assert "branch.protected" in refused.why, refused.why
