"""Who may merge (`model/landing/merge_authority.py`, `authority`, which `model/landing/merge.py`
names beside its `decide`; `settings/landing.py`): each reason of the authority table refuses
the merge agent's merge with its own words, and with none the merge agent merges; a feature's
merge waits while a pull request goes into its branch, whoever asks; `branch.land = "owner"` in
the team's file or in the owner's own refuses the merge agent's `lem land merge` before any call
reaches the forge, and a line he writes while the merge reads git under its lock counts for that
merge.

The cases through the app run on a workspace in the case's folder, `ModelGit` and `LocalForge`
(`wiring.bound` replaced), with the record of export-notes written over the shas the fake git
made."""

import dataclasses
import json
from dataclasses import dataclass
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.addons.inbox import body, merge_reasons
from lem.addons.inbox import merges as inbox_merges
from lem.addons.inbox.source import RowFacts
from lem.app import wiring
from lem.app.landing import frame
from lem.app.landing import merge as merge_app
from lem.app.landing.world import gather, rules
from lem.app.tasks import where
from lem.cli import lazy
from lem.kernel.errors import Refusal
from lem.model.landing import (
    checks,
    feature,
    merge,
    merge_call,
    merge_gap,
    mergeread,
    repair_offer,
)
from lem.model.landing.feature_seen import Feature, Targeting
from lem.model.landing.world import Rules
from lem.model.owner import merges as owner_merges
from lem.model.owner.looks import Look, MergeBasis
from lem.records.criterion import Criterion
from lem.records.landing.propose import GapRound
from lem.records.landing.record import Landing
from lem.settings import places as setting_places
from lem.store import tasks
from unit.landing.export_notes import SLUG, export_notes
from unit.landing.merges import (
    BY_MERGER,
    BY_OWNER,
    MOVED,
    MOVED_TREE,
    SUBJECT,
    alone,
    facing,
    opened,
)
from unit.landing.worlds import (
    BASE,
    BASED,
    BRANCH,
    CHECKED,
    CRITERION,
    PROPOSED,
    PULL,
    READ,
    REVIEWED,
    TIP,
    TREE,
)
from unit.task import spaces

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.landing.merge_asked import Asked
    from lem.model.landing.world import World
    from lem.records.base import Moment
    from lem.records.landing.propose import MergeRead
    from lem.records.record import Record
    from lem.store.places import Workspace

PROJECT = Rules(base="main", land="owner", commands=("true",))
OWN = Rules(base="main", land="owner", own_land=True, commands=("true",))
CALL = replace(READ, verdict="call")
INTO = Targeting(number=7, url="https://github.com/o/p/pull/7", head="docs/teammate")
TEAM = (
    '[branch]\nbase = "main"\nland = "{land}"\nhistory = "squash"\n\n'
    '[checks]\ncommands = ["true"]\n'
)
OWNER_LINE = '[branch]\nland = "owner"\n'
LOCAL = ".lem/settings.local.toml"


def worded(record: Record, **task: object) -> Record:
    """The record with the owner's words `task` on its task (`owner_review`)."""
    return replace(record, task=replace(record.task, **task))


# Each reason of the table: the record and the world that give it, and its words.
REASONS: dict[str, tuple[Record, World, str]] = {
    "a feature": (opened(), facing(feature=Feature()), feature.OWNER),
    "his review word": (
        worded(opened(), owner_review=MOMENT),
        facing(),
        merge.REVIEWS,
    ),
    "not green": (alone(), facing(), merge.NOT_GREEN),
    "criteria moved": (
        opened(proposed=replace(PROPOSED, contract="moved")),
        facing(),
        merge.MOVED,
    ),
    "no careful call": (
        opened(reviews=(replace(REVIEWED, careful=None),)),
        facing(),
        merge.NO_CALL,
    ),
    "land owner in the team's file": (
        opened(),
        facing(rules=PROJECT),
        merge.LAND_OWNER,
    ),
    "land owner in his own file": (opened(), facing(rules=OWN), merge.LAND_OWN),
    "an earlier call to him": (opened(reads=(CALL, READ)), facing(), merge.CALLED),
    "a read that calls him": (opened(reads=(CALL,)), facing(), merge.CALLS),
    "a gap": (
        opened(gap_round=GapRound(tip=TIP, gap="a case is missing", at=MOMENT)),
        facing(),
        merge_gap.HELD,
    ),
}


def refused(found: object) -> Refusal:
    """The refusal; a case fails on anything else."""
    assert isinstance(found, Refusal), found
    return found


@pytest.mark.parametrize("reason", REASONS)
def test_merge_authority_each_reason_refuses_the_merge_agent_in_its_own_words(
    reason: str,
) -> None:
    record, world, words = REASONS[reason]
    assert merge.authority(record, world) == words
    found = refused(merge.decide(record, world, BY_MERGER, TREE))
    assert (found.code, words in found.why) == ("merger-rule", True)


@dataclass(frozen=True)
class Told:
    """What the owner's merge question of a call on export-notes with two criteria must carry,
    on a base that did not move or on one that `moved` and the reply calls safe: each issue
    on the line of the merge agent's reason, each part of the offer's check, and whether his
    bare Repair sends the merge agent's fix."""

    issues: tuple[str, ...]
    check: tuple[str, ...]
    sends_fix: bool
    moved: bool = False


# Export-notes with two criteria (criteria 1 and 2 of
# `docs/plans/2026-12-21-keep-each-merge-issue.md`): the merge agent's rows, its call on a moved
# base, its lines under the rows, and each issue as the owner must read it.
NOTE_ASKS = "Owner: 1. notes.py:12 The note format needs a decision."
NOTE_CUT = "Defect: 1. notes.py:12 The note is cut at 40 characters."
NO_CSV = "Unknown: 2. export.py:40 No run shows the CSV."
SAFE = "Base: safe. The commits that moved main touch neither notes.py nor export.py."
PICKS = "Check: The owner picks the note format."
WHOLE = "Fix: Keep the whole note in notes.py."
ASKS_ISSUE = "1. notes.py:12 The note format needs a decision."
CUT_ISSUE = "1. notes.py:12 The note is cut at 40 characters."
CSV_ISSUE = "2. export.py:40 No run shows the CSV."
ASKED = Told(
    issues=(ASKS_ISSUE, CSV_ISSUE),
    check=("The owner picks the note format.",),
    sends_fix=False,
)
FIXED = Told(issues=(CUT_ISSUE, CSV_ISSUE), check=(CSV_ISSUE,), sends_fix=False)


def on_moved(told: Told) -> Told:
    """`told` on a base that moved after the checks, which the reply calls safe."""
    return dataclasses.replace(told, moved=True)


def lines(*said: str) -> str:
    """The merge agent's reply of the lines `said`, one to a line."""
    return "\n".join(said)


def two_criteria(record: Record) -> Record:
    """`record` with two criteria, so that a reply of two rows covers each of them."""
    second = Criterion(number=2, text="The notes export.", no_test="it keeps behavior")
    criteria = replace(record.task.criteria, criteria=(CRITERION, second))
    return replace(record, task=replace(record.task, criteria=criteria))


def owner_reads(read: MergeRead, told: Told) -> None:
    """The merge question that the owner's Inbox asks of `read`: the offer's one `Check:` line
    names each part of `told`'s check, his bare Repair sends the fix only as `told` says, and the
    line of the merge agent's reason names each issue; one assertion, so a failure shows all."""
    base, tree = (MOVED, MOVED_TREE) if told.moved else (BASE, TREE)
    look = Look(
        record=opened(reads=(read,)),
        basis=MergeBasis(tree=tree, base=base, land="agent"),
    )
    row = next(row for row in owner_merges.merge_rows(look) if row.kind == "merge")
    facts = RowFacts(row=row, look=look, claude=None, now=row.since)
    shown = inbox_merges.review_of(facts)
    assert shown is not None, row
    reason = merge_reasons.reason(shown, (shown,))
    offered = body.offered(shown)
    check = [one for one in offered.splitlines() if one.startswith("Check:")]
    heard = {
        "Check: lines": len(check),
        "check parts missing": [
            one for one in told.check if not any(one in line for line in check)
        ],
        "fix_of, FIX_REPAIR": (
            repair_offer.fix_of(shown) is not None,
            body.FIX_REPAIR in body.choices_of(facts),
        ),
        "issues missing": [one for one in told.issues if one not in reason],
    }
    meant = {
        "Check: lines": 1,
        "check parts missing": [],
        "fix_of, FIX_REPAIR": (told.sends_fix, told.sends_fix),
        "issues missing": [],
    }
    assert heard == meant, (heard, offered, reason)


@pytest.mark.parametrize(
    ("reply", "step", "told"),
    [
        ("Verified: 1. login.py:42 A fresh user can sign in.", "merge", None),
        ("Defect: 1. login.py:42 A new user cannot sign in.", "gap", None),
        ("Owner: 1. login.py:42 A new account needs a decision.", "owner", None),
        ("Unknown: 1. login.py:42 The provider is unavailable.", "owner", None),
        (
            "Verified: 1. login.py:42 Sign-in works.\nCheck: No data loss.",
            "owner",
            None,
        ),
        ("Verified: 2. login.py:42 Other criterion.", "merge-review", None),
        ("Verdict: merge.", "merge-review", None),
        ("Verified: 1. No location.", "merge-review", None),
        (None, "merge-review", None),
        pytest.param(
            lines(NOTE_ASKS, NO_CSV, PICKS),
            "owner",
            ASKED,
            id="owner-unknown-check",
        ),
        pytest.param(
            lines(NOTE_ASKS, NO_CSV, SAFE, PICKS),
            "owner",
            on_moved(ASKED),
            id="owner-unknown-check-moved",
        ),
        pytest.param(
            lines(NOTE_CUT, NO_CSV, WHOLE),
            "owner",
            FIXED,
            id="defect-unknown-fix",
        ),
        pytest.param(
            lines(NOTE_CUT, NO_CSV, SAFE, WHOLE),
            "owner",
            on_moved(FIXED),
            id="defect-unknown-fix-moved",
        ),
    ],
)
def test_merge_authority_with_no_reason_the_merge_agent_merges(
    reply: str | None, step: str, told: Told | None
) -> None:
    """Each row's reply as the merge agent's read, and the step it gives; a row with `told`
    reads two criteria, and the merge question the owner reads of it (`owner_reads`)."""
    moved_base = told is not None and told.moved
    record, world = opened(reads=()), facing()
    if moved_base:
        world = facing(base=MOVED, base_tree=MOVED_TREE)
    brief = mergeread.Briefed(
        tip=TIP,
        base=world.base,
        base_tree=world.base_tree,
        moved=moved_base,
        brief="merge-brief-evidence-one.md",
        by="claude/opus:high",
    )
    if told is not None:
        record = two_criteria(record)
    read = mergeread.decide(record, brief, reply, MOMENT)
    assert not isinstance(read, Refusal)
    if step == "merge-review":
        assert not mergeread.settled(read)
        return
    record = opened(reads=(read,))
    due = merge.lined(record, world)
    if step == "owner":
        assert due.by == "owner"
        if told is not None:
            owner_reads(read, told)
        return
    assert due.step == step
    if step == "gap":
        assert merge.lined(worded(record, owner_review=MOMENT), world).by == "owner"
        spent = opened(
            reads=(read,), gap_round=GapRound(tip=TIP, gap="case", at=MOMENT)
        )
        assert merge.lined(spent, world).by == "owner"
        return
    assert merge.authority(record, world) is None
    assert isinstance(merge.decide(record, world, BY_MERGER, TREE), merge_call.Merging)
    assert world.pull
    for status in ("BLOCKED", "UNKNOWN"):
        held = replace(world, pull=replace(world.pull, merge_status=status))
        assert merge.due(record, held).step == "wait"
        assert (
            refused(merge.decide(record, held, BY_MERGER, TREE)).code == "github-checks"
        )
    moved = replace(world, pull=replace(world.pull, base_oid="a" * 40))
    assert isinstance(merge.decide(record, moved, BY_MERGER, TREE), merge_call.Merging)
    optional = replace(world.pull, merge_status="UNSTABLE")
    assert isinstance(
        merge.decide(record, replace(world, pull=optional), BY_MERGER, TREE),
        merge_call.Merging,
    )
    strict = replace(moved, link_case=True)
    assert refused(merge.decide(record, strict, BY_MERGER, TREE)).code == "base-moved"
    proof = replace(world, link_case=True)
    assert refused(merge.decide(record, proof, BY_MERGER, TREE)).code == "github-checks"
    clean = replace(world.pull, merge_status="CLEAN", base_oid=world.base)
    optional = replace(proof, pull=replace(clean, merge_status="UNSTABLE"))
    assert (
        refused(merge.decide(record, optional, BY_MERGER, TREE)).code == "github-checks"
    )
    assert isinstance(
        merge.decide(record, replace(proof, pull=clean), BY_MERGER, TREE),
        merge_call.Merging,
    )


@pytest.mark.parametrize("asked", [BY_MERGER, BY_OWNER], ids=["merger", "owner"])
def test_a_features_merge_waits_while_a_pull_request_goes_into_its_branch(
    asked: Asked,
) -> None:
    world = facing(feature=Feature(targeting=(INTO,)))
    found = refused(merge.decide(opened(), world, asked, TREE))
    assert found.code == "pulls-into-feature"
    named = (BRANCH in found.why, f"#{INTO.number}" in found.why)
    assert named == (True, True)


@dataclass
class Shop:
    """A workspace in the case's folder, its fake git and forge, and the task's record."""

    space: Workspace
    git: ModelGit
    forge: LocalForge
    home: Path

    @property
    def record(self) -> Record:
        """The task's record as it is now."""
        return tasks.read(self.space.state, SLUG)


def task_record(shop: Shop, tip: str, worktree: Path) -> Record:
    """Export-notes open and green at `tip`, its checks passed, and the merge agent's read
    that says merge on the proposed tip and origin's base, over the shas of the fake git."""
    git, checkout = shop.git, shop.space.checkout
    base = git.remote["main"]
    base_tree = git.tree(checkout, base)
    pull = shop.forge.pulls[1]
    landing = {
        "based": replace(BASED, tip=tip, base=base, before=tip),
        "checked": replace(
            CHECKED,
            tip=tip,
            base=base,
            tree=git.tree(worktree, tip),
            inputs=checks.inputs(rules(shop.space)),
        ),
        "reviews": (replace(REVIEWED, tip=tip),),
        "pushed": tip,
        "proposed": replace(PROPOSED, tip=tip, base=base, green=True, reasons=()),
        "pull": replace(PULL, number=1, url=pull.url),
    }
    record = export_notes(
        replace(READ, tip=tip, base=base, base_tree=base_tree), reasons=()
    )
    made = replace(record.landing or Landing(), **landing)
    return replace(record, task=replace(record.task, status="open"), landing=made)


def shop_of(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, team: str, local: str | None
) -> Shop:
    """A workspace whose team's file is `team` and whose local file is `local` (None, no
    file), with export-notes open at its pull request, and the ports bound to the fakes."""
    home = tmp_path / "config"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home))
    checkout = tmp_path / "shop"
    git = ModelGit.init(checkout, {"README.md": b"The shop.\n"})
    space = spaces.workspace(checkout, team)
    if local is not None:
        (checkout / LOCAL).write_text(local, encoding="utf-8")
    forge = LocalForge(remote=git)
    shop = Shop(space=space, git=git, forge=forge, home=home)
    tasks.create(space.state, export_notes())
    worktree = where.worktree(space, SLUG)
    git.worktree_add(checkout, worktree, BRANCH, "main")
    (worktree / "notes.md").write_text("Export the notes.\n", encoding="utf-8")
    tip = git.commit(worktree, "docs: export the notes", ("notes.md",))
    assert isinstance(tip, str)
    git.push(worktree, BRANCH, None, commit=tip)
    forge.open_pull(BRANCH, "main", "Export the notes", "")
    made = task_record(shop, tip, worktree)
    tasks.update(
        space.state, SLUG, lambda _: made, tasks.read(space.state, SLUG).revision
    )
    monkeypatch.setattr(wiring, "bound", lambda place: fake_ports(git, forge))
    return shop


def merged_by_merger(
    shop: Shop, capsys: pytest.CaptureFixture[str]
) -> dict[str, object]:
    """`lem land merge export-notes --by merger --message SUBJECT` in this process: its
    envelope."""
    argv = ["--repo", str(shop.space.checkout), "land", "merge", SLUG]
    lazy.main([*argv, "--by", "merger", "--message", SUBJECT])
    return json.loads(capsys.readouterr().out)


def merger_rule(envelope: dict[str, object], words: str) -> None:
    """The envelope is the refusal `merger-rule` whose why carries `words`, the reason."""
    assert envelope.get("refusal") is not None, envelope
    refusal = envelope["refusal"]
    assert isinstance(refusal, dict)
    why = refusal["why"]
    assert isinstance(why, str)
    assert (refusal["code"], words in why) == ("merger-rule", True)


@pytest.mark.parametrize(
    ("land", "own", "words"),
    [
        pytest.param(
            "agent",
            OWNER_LINE,
            merge.LAND_OWN,
            id="his-local-file",
        ),
        pytest.param(
            "owner",
            None,
            merge.LAND_OWNER,
            id="the-teams-file",
        ),
    ],
)
def test_a_file_that_says_owner_refuses_the_merge_agents_merge_and_no_call_reaches_the_forge(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    land: str,
    own: str | None,
    words: str,
) -> None:
    shop = shop_of(tmp_path, monkeypatch, TEAM.format(land=land), own)
    merger_rule(merged_by_merger(shop, capsys), words)
    assert shop.forge.merge_calls == []


def test_with_his_own_files_unread_the_same_merge_reaches_the_forge(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """The control case: the setup reaches the forge, and only his local file stops it."""
    shop = shop_of(tmp_path, monkeypatch, TEAM.format(land="agent"), OWNER_LINE)
    monkeypatch.setattr(setting_places, "OWN", ())
    envelope = merged_by_merger(shop, capsys)
    assert envelope.get("refusal") is None, envelope
    assert shop.forge.merge_calls == [(1, shop.git.remote[BRANCH])]


def test_a_home_line_written_under_the_merge_lock_refuses_the_merge_agent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The world is gathered again under the lock with `land = "agent"`; then the decision
    reads git for the tree of the checks' base, and during that read the owner writes
    `land = "owner"` in his home file. Who merges is read last, so the merge agent is
    refused, and no call goes."""
    shop = shop_of(tmp_path, monkeypatch, TEAM.format(land="agent"), None)
    ports = fake_ports(shop.git, shop.forge)
    record = shop.record
    world = gather(ports, shop.space, record, MOMENT, fetch=False)
    context = frame.Context(
        ports=ports, workspace=shop.space, record=record, world=world
    )
    armed: list[bool] = []
    tree = shop.git.tree

    def tree_while_he_writes(at: Path, rev: str) -> str:
        """Git's read of a tree; the first after the gather under the lock is the read of
        the checks' base, during which the owner saves his line."""
        if armed:
            armed.clear()
            (shop.home / "lem").mkdir(parents=True, exist_ok=True)
            (shop.home / "lem" / "settings.toml").write_text(OWNER_LINE)
        return tree(at, rev)

    def gathered(
        ports: wiring.Ports,
        space: Workspace,
        record: Record,
        now: Moment,
        *,
        fetch: bool,
    ) -> World:
        """The world gathered under the lock, after which the owner's write is armed."""
        found = gather(ports, space, record, now, fetch=fetch)
        armed.append(True)
        return found

    monkeypatch.setattr(shop.git, "tree", tree_while_he_writes)
    monkeypatch.setattr(frame, "gather", gathered)
    with pytest.raises(Refusal) as stopped:
        merge_app.act(context, asked=BY_MERGER, say=lambda line: None)
    refusal = stopped.value
    assert (refusal.code, merge.LAND_OWN in refusal.why) == ("merger-rule", True)
    assert not armed
    assert shop.forge.merge_calls == []
    assert (shop.record.landing or Landing()).intent is None
