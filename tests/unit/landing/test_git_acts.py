"""The rules of Lem's acts on git, at the unit level
(`docs/plans/2026-12-11-suite-git-acts-and-cleanup.md`, task 3; area 3 of the merged list).

C047 (`invariants`): each branch of the protected list is refused for a push, a delete and a
merge; the base is refused for a push and a delete and takes the merge of its pull request, but
not when the protected list names it too; a task's branch is refused for none. C048: the step
`propose` refuses a task whose branch is protected or is the base, before any push and any write
on the forge. C049: a proposal adopts only the pull request whose head is Lem's recorded push.
C050: the landing's push refuses a branch that moved after the step read it, and pushes nothing.
C053, C054, C055 (`clean`): the cleanup keeps a detached, rebasing, merging, picking or
elsewhere-registered worktree, a dropped task's branch with commits no base holds, and a landed
branch with work past the merged head. C059: the checkout that follows the base is the main
checkout or the owner's linked worktree on the base, and none otherwise.
"""

import dataclasses
import html
import io
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest
from msgspec.structs import replace
from PIL import Image

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import (
    explainer_end,
    explainer_held,
    explainer_made,
    explainer_page,
    explainer_round,
    frame,
    merge_world,
    propose,
    propose_push,
)
from lem.app.tasks import where
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.landing import clean, invariants
from lem.model.landing import propose as proposal
from lem.model.landing.world import Rules
from lem.store import places, tasks
from unit.landing.proposals import FULL_NOTES
from unit.landing.worlds import (
    BRANCH,
    MERGED,
    OTHER,
    PREPARED,
    RULES,
    SEEN,
    TIP,
    task,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.base import Moment
    from lem.records.record import Record

NOW = clock.now()
PAGE = "<!DOCTYPE html>\n<html><body><main>The change{0}</main></body></html>\n"
MARKDOWN = "# The change of fix-the-login\n{0}"
PROTECTED = replace(RULES, protected=("stable",))
# A part's base is its feature's branch, which the owner may protect too.
FEATURE = "feature/report-notes"
FEATURE_BASE = Rules(base=FEATURE, commands=("true",), protected=(FEATURE,))
ACTS = ("pushes", "deletes", "merges")
INVARIANTS = [
    *[("stable", PROTECTED, does, True) for does in ACTS],
    ("main", PROTECTED, "pushes", True),
    ("main", PROTECTED, "deletes", True),
    ("main", PROTECTED, "merges", False),
    (FEATURE, FEATURE_BASE, "merges", True),
    *[(BRANCH, PROTECTED, does, False) for does in ACTS],
]


def png() -> bytes:
    """A small PNG picture, as `take-screenshot` writes one."""
    kept = io.BytesIO()
    Image.new("RGB", (8, 4), "white").save(kept, "PNG")
    return kept.getvalue()


def seen_of(
    space: places.Workspace, *, skill: bool = True, tip: str = TIP, now: Moment = NOW
) -> explainer_round.Seen:
    """What `lem land explainer` reads while the landing prepares."""
    record = tasks.read(space.state, "fix-the-login")
    return explainer_round.Seen(
        record=record,
        state=space.state,
        folder=places.task_folder(space.state, record.task.slug),
        worktree=space.checkout / ".lem" / "worktrees" / record.task.slug,
        tip=tip,
        skill=skill,
        now=now,
    )


def drafted(
    folder: Path, tip: str = TIP, picture: bytes = b"", lines: tuple[str, ...] = ()
) -> explainer_made.Drafts:
    """The builder's three drafts of the page of `tip`, where the command names them, each
    with `lines` copied in, the lines Lem gives the page that `--made` holds."""
    found = explainer_made.drafts_of(folder, tip)
    assert found.picture is not None
    found.page.parent.mkdir(parents=True, exist_ok=True)
    shown = "".join(f"<p>{html.escape(line)}</p>" for line in lines)
    found.page.write_text(PAGE.format(shown), encoding="utf-8")
    found.markdown.write_text(
        MARKDOWN.format("".join(f"\n{line}\n" for line in lines)), encoding="utf-8"
    )
    found.picture.write_bytes(picture or png())
    return found


@pytest.mark.parametrize(
    ("branch", "rules", "does", "refused"),
    INVARIANTS,
    ids=[f"{row[0].replace('/', '-')}-{row[2]}" for row in INVARIANTS],
)
def test_invariants_refuse_the_protected_branches_and_the_base_outside_its_merge(
    branch: str, rules: Rules, does: str, *, refused: bool
) -> None:
    found = invariants.protected(branch, rules, does)
    if refused:
        assert isinstance(found, Refusal), f"Lem {does} {branch}"
        assert found.code == "protected", found.why
    else:
        assert found is None, found.why


def landed_on(tmp_path: Path) -> tuple[ModelGit, frame.Context]:
    """A task whose branch is one commit over origin's `main` in its worktree, prepared for
    its proposal, with the page and the picture of its tip made in round 1."""
    git = ModelGit.init(tmp_path, {"login.py": b"enabled = True\n"})
    space = workspace(tmp_path)
    base = git.fetched["main"]
    tree = {**git.objects[base].tree, "login.py": b"enabled = False\n"}
    tip = git.branches[BRANCH] = git.store(tree, (base,), "fix: the login")
    record = tasks.create(space.state, task(**PREPARED))
    path = where.worktree(space, record.task.slug)
    git.worktree_add(space.checkout, path, BRANCH, "main")
    seen = seen_of(space, tip=tip)
    # The page holds the verdict of a green proposal and the checks line, which `--made` holds.
    lines = explainer_held.held_lines(seen.record, ())
    drafts = drafted(seen.folder, tip, lines=lines)
    explainer_end.ended(
        seen, explainer_page.Ended(tip=tip, drafts=drafts), 1, lambda: ()
    )
    forge = LocalForge(remote=git)
    found = world(base=base, base_in_tip=True, tip=tip, local=tip)
    context = frame.Context(
        ports=fake_ports(git, forge), workspace=space, record=record, world=found
    )
    return git, context


@pytest.mark.parametrize("row", ["protected", "base"])
def test_a_proposal_from_a_protected_branch_or_the_base_pushes_and_writes_nothing(
    tmp_path: Path, row: str
) -> None:
    git, context = landed_on(tmp_path)
    shared = (
        replace(context.world, rules=replace(RULES, protected=(BRANCH,)))
        if row == "protected"
        else replace(context.world, branch="main")
    )
    context = dataclasses.replace(context, world=shared)
    remote = dict(git.remote)
    notes = tmp_path / "notes.md"
    notes.write_text(FULL_NOTES, encoding="utf-8")
    with pytest.raises(Refusal) as refused:
        propose.act(context, title="fix: the login", notes=str(notes))
    forge = context.ports.forge
    assert isinstance(forge, LocalForge)
    assert git.remote == remote, f"the proposal from the {row} branch pushed"
    assert (forge.pulls, forge.bodies, forge.notes) == ({}, {}, {})
    assert refused.value.code == "protected", refused.value.why


ADOPTED = [
    ("recorded-push", TIP, True),
    ("other-head", OTHER, False),
    ("no-push", None, False),
]


@pytest.mark.parametrize(
    ("pushed", "adopts"), [row[1:] for row in ADOPTED], ids=[row[0] for row in ADOPTED]
)
def test_a_proposal_adopts_only_the_pull_request_at_lems_recorded_push(
    pushed: str | None, *, adopts: bool
) -> None:
    found = proposal.adopted(task(pushed=pushed), world(candidates=(SEEN,)))
    if adopts:
        assert found == SEEN
    else:
        assert isinstance(found, Refusal), f"it adopted {found}"
        assert found.code == "foreign-pull", found.why


def test_the_landings_push_refuses_a_branch_that_moved_after_the_step_read_it(
    tmp_path: Path,
) -> None:
    context = Mock()
    context.workspace = workspace(tmp_path)
    context.world = world()
    context.ports.git.tip.return_value = OTHER
    with pytest.raises(Refusal) as refused:
        propose_push.sent(context, None)
    context.ports.git.push.assert_not_called()
    assert refused.value.code == "tip", refused.value.why


# The inputs the kept cases of `tests/model/test_clean.py` leave, each by the result the code
# gives: a refusal by its code, or the sweep that keeps a dropped task's branch.
CLEANS = {
    "detached": ("dropped", {}, {}, clean.Facts(on_branch=False), "in-use"),
    "rebasing": ("dropped", {}, {"rebasing": True}, clean.Facts(), "in-use"),
    "merging": ("dropped", {}, {"merging": True}, clean.Facts(), "in-use"),
    "picking": ("dropped", {}, {}, clean.Facts(picking=True), "in-use"),
    "elsewhere": (
        "dropped",
        {},
        {"tip": None},
        clean.Facts(registered="/elsewhere"),
        "registered",
    ),
    "dropped-with-commits": ("dropped", {}, {}, clean.Facts(), None),
    "work-past-the-merge": (
        "landed",
        {"merged": MERGED},
        {"local": OTHER, "tip": OTHER, "remote": OTHER},
        clean.Facts(after_merged=True),
        "unmerged",
    ),
}


@pytest.mark.parametrize("row", CLEANS)
def test_the_cleanup_keeps_what_holds_work_of_its_own(row: str) -> None:
    status, landing, fields, facts, code = CLEANS[row]
    record: Record = task(status, **landing)
    found = clean.decide(record, world(**fields), facts)
    if code is not None:
        assert isinstance(found, Refusal), f"the {row} cleanup removes {found}"
        assert found.code == code, found.why
        return
    assert isinstance(found, clean.Sweep), found.why
    assert (found.worktree, found.branch) == (True, False), "the branch goes"
    assert found.branch_left is not None
    assert BRANCH in found.branch_left


def git_dir(checkout: Path, head: str) -> Path:
    """The main checkout's own `.git`, with its HEAD on the branch `head`."""
    admin = checkout / ".git"
    admin.mkdir(parents=True)
    (admin / "HEAD").write_text(f"ref: refs/heads/{head}\n")
    return admin


def linked(admin: Path, owner: Path, head: str) -> None:
    """The owner's linked worktree at `owner`, with its HEAD on the branch `head`."""
    entry = admin / "worktrees" / owner.name
    entry.mkdir(parents=True)
    (entry / "HEAD").write_text(f"ref: refs/heads/{head}\n")
    (entry / "gitdir").write_text(f"{owner / '.git'}\n")


@pytest.mark.parametrize("row", ["main-checkout", "linked-worktree", "neither"])
def test_the_base_follows_in_the_checkout_on_the_base_only(
    tmp_path: Path, row: str
) -> None:
    checkout, owner = tmp_path / "checkout", tmp_path / "owner-wip"
    admin = git_dir(checkout, "main" if row == "main-checkout" else BRANCH)
    linked(admin, owner, "main" if row == "linked-worktree" else "owner-wip")
    context = Mock()
    context.workspace.checkout = checkout
    context.world = world()
    expected = {"main-checkout": checkout, "linked-worktree": owner, "neither": None}
    assert merge_world.base_checkout(context) == expected[row]
