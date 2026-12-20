"""The pull request of a task that runs without the owner (criterion 4 of
`docs/plans/2026-12-07-one-contract-autonomous-from-the-start.md`, task 2).

The task `export-notes-in-order` that the key `--auto` opened, and a night's task, new or of Lem
0.4.26, reach their pull request through `lem land propose` (`app/landing/propose.py:act`, with
the facts only git shows given as the gates read them): the push's write writes the owner's merge
mark, so that who merges is the owner, and the text says that he reviews it before the merge. The
merge rule refuses the merge agent's merge of a task that runs without him, mark or not.
"""

import dataclasses
from datetime import date
from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import (
    frame,
    link_case,
    merge_notes,
    propose_onto,
    propose_seen,
)
from lem.app.landing import propose as land_propose
from lem.app.landing.propose_picture import Picture
from lem.model.landing import merge
from lem.model.landing.propose_facts import Facts
from lem.model.task import merge_mark
from lem.records.decisions import Taken
from lem.store import tasks
from unit.landing.merges import BY_MERGER, facing, opened
from unit.landing.worlds import (
    APPROVED,
    BRANCH,
    MOMENT,
    PREPARED,
    RULES,
    TIP,
    task,
    world,
)
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.records.record import Record

SLUG = "export-notes-in-order"
TITLE = "feat: the export keeps the notes in their order"
NIGHT = date(2026, 12, 7)


def way(record: Record, **fields: object) -> Record:
    """`record` as the task `export-notes-in-order`, with the task's `fields` over it."""
    return replace(record, task=replace(record.task, slug=SLUG, **fields))


def keyed(record: Record) -> Record:
    """`record` as the open of `/lem new ... --auto` writes it (`app/tasks/opening.py`)."""
    opened_at = record.task.opened
    return way(record, autonomous=True, mode="alone", mode_since=opened_at)


def nights(record: Record) -> Record:
    """`record` as a night's open of this release writes it."""
    return replace(keyed(record), task=replace(keyed(record).task, night=NIGHT))


def old_nights(record: Record) -> Record:
    """`record` as a night's open of Lem 0.4.26 wrote it: no `autonomous`, the night's word."""
    opened_at = record.task.opened
    return way(record, night=NIGHT, mode="alone", mode_since=opened_at)


type Way = Callable[[Record], Record]

WAYS: dict[str, Way] = {
    "auto": keyed,
    "night": nights,
    "legacy-night": old_nights,
}


@dataclasses.dataclass(frozen=True)
class Proposed:
    """What one `lem land propose` left: the task's record, and the forge."""

    record: Record
    forge: LocalForge
    git: ModelGit


def pictured(tmp_path: Path) -> Picture:
    """The picture of the explainer page of `TIP` in round 1, as the landing's builder made it
    before the proposal (`propose_picture.picture_ready`); the forge checks only its file."""
    path = tmp_path / "explainer.png"
    path.write_bytes(b"png")
    page = f".lem/state/tasks/{SLUG}/explainer/{TIP}/explainer.html"
    return Picture(path=path, tip=TIP, round=1, page=page)


def proposed(
    tmp_path: Path,
    made: Record,
    monkeypatch: pytest.MonkeyPatch,
    *,
    verified: bool = False,
) -> Proposed:
    """`lem land propose` of the record `made`, its tip on origin as Lem pushed it, with the
    facts only git shows given as the gates read them, and the picture of its explainer page
    made."""
    git = ModelGit.init(tmp_path, {"README.md": b"readme\n"})
    git.remote[BRANCH] = TIP
    forge = LocalForge(remote=git)
    space = workspace(tmp_path)
    record = tasks.create(space.state, made)
    monkeypatch.setattr(
        propose_seen, "gathered", lambda _context, _notes: Facts(notes="none\n")
    )
    monkeypatch.setattr(propose_onto, "seen", lambda _context: False)
    picture = pictured(tmp_path)
    monkeypatch.setattr(land_propose, "picture_ready", lambda _context: picture)
    context = frame.Context(
        ports=fake_ports(git, forge),
        workspace=space,
        record=record,
        world=world(remote=TIP, remote_in_tip=True, link_case=verified),
    )
    land_propose.act(context, title=TITLE, notes="notes.md")
    return Proposed(record=tasks.read(space.state, SLUG), forge=forge, git=git)


def text_lines(done: Proposed) -> list[str]:
    """The lines of the text of the pull request the forge holds."""
    (pull,) = done.forge.pulls.values()
    return pull.body.splitlines()


# ---- criterion 4: the owner's merge ----


def link_proof(folder: Path, record: Record, change: str) -> bool:
    page = "docs/index.md"
    tree = {
        page: b"[Install](Install.md)\n",
        "docs/install.md": b"Install\n",
        ".lem/settings.toml": b'[branch]\nbase = "main"\nfix_link_case = true\n',
    }
    git = ModelGit.init(folder, tree)
    (folder / page).write_text(change)
    tip = git.commit(folder, "docs: fix the link", (page,))
    assert isinstance(tip, str)
    rules = replace(RULES, fix_link_case=True)
    view = world(rules=rules, base=git.remote["main"], tip=tip)
    return link_case.proved(git, folder, record, view)


@pytest.mark.parametrize(
    ("made", "change", "allowed"),
    [
        *(pytest.param(fn, None, False, id=name) for name, fn in WAYS.items()),
        pytest.param(keyed, "[Install](install.md)\n", True, id="case-only"),
        pytest.param(nights, "[Install](install.md)\n", False, id="never-night"),
        pytest.param(keyed, "[Install](start.md)\n", False, id="other-target"),
        pytest.param(keyed, "[Install](install.md)\nextra\n", False, id="extra-edit"),
        pytest.param(keyed, "[Read](install.md)\n", False, id="label"),
    ],
)
def test_the_proposal_writes_the_owners_merge_mark_and_names_him_who_merges(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    made: Way,
    change: str | None,
    *,
    allowed: bool,
) -> None:
    record = made(task(**PREPARED))
    if change:
        approval = replace(APPROVED, by="alone")
        record = way(
            record, criteria=replace(record.task.criteria, approvals=(approval,))
        )
        assert link_proof(tmp_path / "source", record, change) is allowed
    done = proposed(tmp_path, record, monkeypatch, verified=allowed)
    if allowed:
        live = done.record
        assert (
            live.landing and live.landing.proposed and live.landing.proposed.link_case
        )
        assert live.task.owner_review is None
        assert live.landing.proposed.who_acts == "merger"
        assert "verified the case" in text_lines(done)[0]
        fresh = facing(link_case=True)
        assert merge.authority(live, fresh, verdict=False) is None
        assert merge.authority(live, facing(), verdict=False) == merge.WITHOUT
        assert (
            merge.authority(live, replace(fresh, tip="c" * 40), verdict=False)
            == merge.WITHOUT
        )
        assert (
            merge.authority(live, replace(fresh, base="e" * 40), verdict=False)
            == merge.WITHOUT
        )
        held = way(live, owner_review=MOMENT)
        assert merge.authority(held, fresh, verdict=False) is not None
        return
    assert done.record.task.owner_review == MOMENT
    mark = done.record.task.decisions[-1]
    assert isinstance(mark, Taken)
    assert (mark.by, mark.what, mark.why) == (
        "owner",
        "who merges the task",
        "autonomous",
    )
    landing = done.record.landing
    assert landing is not None and landing.proposed is not None
    assert landing.proposed.who_acts == "owner"
    lines = text_lines(done)
    assert (
        "The owner reviews this one before the merge: it ran without him from its start."
        in lines
    )
    assert "The owner reviews this one before the merge, by his word." not in lines


@pytest.mark.parametrize("made", WAYS.values(), ids=WAYS.keys())
def test_the_merge_agent_may_not_merge_a_task_without_the_owner_mark_or_not(
    made: Way,
) -> None:
    plain = opened()
    assert merge.authority(plain, facing()) is None
    unmarked = made(plain)
    assert unmarked.task.owner_review is None
    refused = merge.merger_refusal(unmarked, facing(), BY_MERGER)
    assert (None if refused is None else refused.code) == "merger-rule"
    why = merge.authority(unmarked, facing())
    assert why == "the task ran without the owner, so he reviews it before the merge"
    assert merge.due(unmarked, facing()).by == "owner"
    marked = merge_mark.autonomous(unmarked, MOMENT)
    assert merge.authority(marked, facing()) == merge.WITHOUT
    assert merge_notes.wanted(marked, None) == (
        "The owner reviews this one before the merge: it ran without him from its start.",
    )
