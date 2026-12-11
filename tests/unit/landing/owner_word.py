"""The pull request of an open task that waits for a merge, and `lem land merge` run on it in this
process, through the command's own tree (`lem.cli.lazy.main`), as the task's session runs it.

The task is the plain landing's open one (`merges.opened`): proposed at 10:00 (`MOMENT`), its
checks passed on origin's base, its pull request 1 open at the proposed tip. Git is the model
(`fakes.git.ModelGit`), the forge `LocalForge`, and the world each step reads is the one the
case names (`gather` replaced in every module of the landing that reads it), with the pull
request as the forge shows it now. The forge's merge is GitHub's: it keeps the subject and the
body Lem sends (`calls`) and merges at once, with no git object made.
"""

import importlib
import json
import pkgutil
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.app import landing as landing_package
from lem.app import wiring
from lem.app.landing import world as worlds
from lem.app.landing.pull_identity import seen
from lem.cli import lazy
from lem.ports.forge_facts import MergeDone, Pull
from lem.store import tasks
from unit.landing.merges import SUBJECT, facing, opened
from unit.landing.worlds import BRANCH, CHECKED, MERGE, PULL, TIP
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    import pytest

    from lem.model.landing.world import World
    from lem.ports.forge_facts import MergeMethod, MergeOutcome, MergeText
    from lem.records.record import Record
    from lem.store.places import Workspace

SLUG = "fix-the-login"
# The proposal's moment, and the owner's turns after and before it.
PROPOSED = MOMENT
BODY = "The login works again.\n"


def minutes(count: int) -> datetime:
    """The moment `count` minutes after the proposal (before it, for a negative count)."""
    return PROPOSED + timedelta(minutes=count)


@dataclass
class Shop:
    """The workspace, its git and forge, the merge calls with the text Lem sent, and the
    origin base's commit."""

    space: Workspace
    git: ModelGit
    forge: LocalForge
    base: str
    calls: list[MergeText] = field(default_factory=list)

    @property
    def checkout(self) -> Path:
        return self.space.checkout

    def record(self) -> Record:
        """The task's record now."""
        return tasks.read(self.space.state, SLUG)

    def raw(self) -> str:
        """The task's record as its file holds it."""
        from lem.store import places

        return (places.task_folder(self.space.state, SLUG) / "task.json").read_text()

    def pull(self) -> Pull:
        """The pull request as GitHub shows it now."""
        return self.forge.pulls[PULL.number]

    def merge(
        self,
        number: int,
        head: str,
        method: MergeMethod,
        text: MergeText,
        *,
        at_call: Callable[[], None],
    ) -> MergeOutcome:
        """GitHub's merge of the head named: kept with its text, and merged at once."""
        at_call()
        self.forge.merge_calls.append((number, head))
        self.calls.append(text)
        pull = self.forge.pulls[number]
        if pull.state != "open" or pull.head != head:
            from lem.ports.forge_facts import MergeDenied

            return MergeDenied(kind="tip", said="Head branch was modified")
        self.forge.pulls[number] = replace(
            pull,
            state="merged",
            merge_commit=MERGE,
            merged_head=head,
            base_parent=self.base,
        )
        return MergeDone(commit=MERGE, merged_head=head, base_parent=self.base)


def shop(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, record: Record | None = None
) -> Shop:
    """The open task of `record` (the plain open landing, by default) in a workspace of
    `tmp_path`, its ports bound, and the world each step reads."""
    hermetic(monkeypatch)
    checkout = tmp_path / "shop"
    git = ModelGit.init(checkout, {"README.md": b"The login.\n"})
    base = git.tip(checkout, "refs/heads/main")
    assert base is not None
    space = workspace(checkout)
    made = record or opened()
    assert made.landing is not None
    tree = git.tree(checkout, base)
    reads = tuple(replace(one, base=base, base_tree=tree) for one in made.landing.reads)
    landing = replace(made.landing, checked=replace(CHECKED, base=base), reads=reads)
    tasks.create(space.state, replace(made, landing=landing))
    forge = LocalForge(remote=git)
    forge.pulls[PULL.number] = Pull(
        number=PULL.number,
        url=PULL.url,
        title=PULL.title,
        body=BODY,
        state="open",
        author=forge.login,
        head=TIP,
        head_ref=BRANCH,
        base="main",
        mergeable="mergeable",
    )
    forge.bodies[PULL.number] = BODY
    found = Shop(space=space, git=git, forge=forge, base=base)
    monkeypatch.setattr(forge, "merge", found.merge)
    ports = fake_ports(git, forge)
    monkeypatch.setattr(wiring, "bound", lambda place: ports)

    def gathered(*_: object, **__: object) -> World:
        return facing(
            pull=seen(found.pull()),
            base=base,
            base_tree=tree,
        )

    seen_as(monkeypatch, gathered)
    monkeypatch.chdir(tmp_path)
    return found


def hermetic(monkeypatch: pytest.MonkeyPatch) -> None:
    """No session of the machine's reaches a case: the Claude Code session and the task that
    the shell running the tests may name are gone, and a case names its own."""
    for name in ("CLAUDE_CODE_SESSION_ID", "CLAUDE_CONFIG_DIR", "LEM_TASK"):
        monkeypatch.delenv(name, raising=False)


def seen_as(monkeypatch: pytest.MonkeyPatch, gathered: Callable[..., World]) -> None:
    """Every read of the world in the landing gives `gathered`: the function `gather` of
    `app/landing/world.py`, and each module of the landing that imported it by name.

    Each module is imported before `worlds.gather` is replaced: a module imported for the first
    time after it would take the case's `gathered` by name, which the case's undo never puts
    back, and every later case of the process would read this case's world."""
    modules = [
        importlib.import_module(f"lem.app.landing.{info.name}")
        for info in pkgutil.iter_modules(landing_package.__path__)
    ]
    for module in modules:
        if module is not worlds and getattr(module, "gather", None) is worlds.gather:
            monkeypatch.setattr(module, "gather", gathered)
    monkeypatch.setattr(worlds, "gather", gathered)


def lem(capsys: pytest.CaptureFixture[str], where: Path, *argv: str) -> dict[str, Any]:
    """`lem --repo WHERE ARGV` in this process: its envelope, with its exit code."""
    code = lazy.main(["--repo", str(where), *argv])
    said = capsys.readouterr()
    assert said.out, (code, said.err)
    return {**json.loads(said.out), "code": code}


def proofs_named(said: dict[str, Any]) -> None:
    """A refusal, exit 1, whose fix names both proofs of the owner's word."""
    assert (said["code"], said["ok"]) == (1, False), said
    refusal = said["refusal"]
    assert isinstance(refusal, dict), said
    assert "--typed" in refusal["fix"], refusal
    assert "--reply" in refusal["fix"], refusal


def owner_merge(*more: str) -> tuple[str, ...]:
    """`lem land merge SLUG --by owner --tip TIP --message SUBJECT`, today's words for his
    merge of the whole proposed tip where the branch lands as one commit, and `more`."""
    return (
        "land",
        "merge",
        SLUG,
        "--by",
        "owner",
        "--tip",
        TIP,
        "--message",
        SUBJECT,
        *more,
    )
