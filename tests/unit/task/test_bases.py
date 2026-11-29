"""The base of a task (`app/tasks/bases.py`): the recorded base once a round started, else the
feature's branch for a part, else the settings' base; a part whose feature does not read, has
ended or has no branch on origin is refused. And `Task.part_of`, a key Lem 0.4.2 reads past."""

from typing import TYPE_CHECKING, Literal
from unittest.mock import Mock

import msgspec
import pytest
from msgspec.structs import replace

from fakes.command import lem
from fakes.records import MOMENT, record
from fakes.repo import RealRepo
from lem.app.landing import world as landing_world
from lem.app.tasks import bases
from lem.kernel.errors import Refusal
from lem.model.task import resumes
from lem.records.base import Day, Frozen, Moment, Slug
from lem.records.criteria import Criteria
from lem.records.decisions import Decision
from lem.records.holds import Hold
from lem.records.landing.record import Landing
from lem.records.questions import Question
from lem.records.record import Record
from lem.records.task import Shape, Status
from lem.records.tickets import Ticket
from lem.records.work import Investigation, Plan, Span, StandIn, Talk
from unit.landing.merges import opened
from unit.landing.worlds import BASE, TREE
from unit.task.spaces import made, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.store.places import Workspace

FEATURE = "save-items"
FEATURE_BRANCH = f"feature/{FEATURE}"
PART = "save-endpoint"
STABLE = '[branch]\nbase = "stable"\n'
SHAPE = Shape(type="feat", why="a part", track="small")


class OldTask(Frozen, frozen=True, kw_only=True):
    """`Task` of Lem 0.4.2 (`src/lem/records/task.py` at `f8e4a91b`), copied: every key it
    reads, and none it does not."""

    slug: Slug
    ask: str
    opened: Moment
    status: Status
    since: Moment
    hold: Hold | None = None
    branch: str | None = None
    backlog_item: str | None = None
    resumed_from: Slug | None = None
    ticket: Ticket | None = None
    night: Day | None = None
    plan_only: bool = False
    after: tuple[Slug, ...] = ()
    order: str | None = None
    mode: Literal["with-owner", "alone"] = "with-owner"
    mode_since: Moment | None = None
    shape: Shape | None = None
    owner_careful: Moment | None = None
    lead: Literal["builder", "session", "small"] | None = None
    plan: Plan | None = None
    investigation: Investigation | None = None
    talk: Talk | None = None
    spans: tuple[Span, ...] = ()
    stand_ins: tuple[StandIn, ...] = ()
    criteria: Criteria = Criteria()
    decisions: tuple[Decision, ...] = ()
    questions: tuple[Question, ...] = ()


class OldRecord(Frozen, frozen=True, kw_only=True, omit_defaults=False):
    """`Record` of Lem 0.4.2, around its `Task`."""

    schema: int = 1
    release: str
    revision: int = 0
    task: OldTask
    landing: Landing | None = None
    journal: tuple[object, ...] = ()


OLD = OldRecord(
    release="0.4.2",
    revision=3,
    task=OldTask(
        slug=FEATURE,
        ask="save the items",
        opened=MOMENT,
        status="queued",
        since=MOMENT,
        branch=FEATURE_BRANCH,
        after=("save-endpoint", "ios-save-button"),
        order="after save-endpoint",
        shape=Shape(type="feat", why="a new ability", track="full", then="lead"),
        lead="session",
    ),
)


def test_a_task_record_of_lem_0_4_2_reads_as_no_part_and_is_written_back_the_same() -> (
    None
):
    body = msgspec.json.encode(OLD)
    read = msgspec.json.decode(body, type=Record)
    assert read.task.part_of is None
    assert msgspec.json.decode(msgspec.json.encode(read)) == msgspec.json.decode(body)


def test_a_part_written_now_keeps_every_key_lem_0_4_2_reads() -> None:
    old = msgspec.json.decode(msgspec.json.encode(OLD), type=Record)
    part = replace(old, task=replace(old.task, slug=PART, part_of=FEATURE))
    written = msgspec.json.decode(msgspec.json.encode(part))
    before = msgspec.json.decode(msgspec.json.encode(OLD))["task"]
    assert written["task"].pop("part_of") == FEATURE
    assert written["task"] == {**before, "slug": PART}
    read_by_old = msgspec.json.decode(msgspec.json.encode(part), type=OldRecord)
    assert read_by_old.task == replace(OLD.task, slug=PART)


def on_origin(*branches: str) -> Mock:
    """A git whose origin has `branches`, each at `BASE`."""
    git = Mock()
    git.remote_head.side_effect = lambda _where, branch: (
        BASE if branch in branches else None
    )
    return git


def feature(where: Workspace, **fields: object) -> None:
    """The feature's record: queued on its branch, with `fields` over it."""
    made(where, FEATURE, **{"branch": FEATURE_BRANCH, **fields})


def part(**fields: object) -> Record:
    """The part's record: building, a part of the feature, with `fields` over it."""
    return record(PART, **{"status": "building", "part_of": FEATURE, **fields})


def refused(where: Workspace, chosen: Record, git: Mock | None = None) -> Refusal:
    with pytest.raises(Refusal) as error:
        bases.chosen(git or on_origin(FEATURE_BRANCH), where, chosen)
    assert error.value.code == "part-of"
    return error.value


def test_a_task_with_no_landing_and_no_feature_takes_the_settings_base(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, STABLE)
    git = on_origin()
    assert bases.chosen(git, where, record(status="building")) == "stable"
    git.remote_head.assert_not_called()


def test_a_part_takes_its_features_branch_on_origin(tmp_path: Path) -> None:
    where = workspace(tmp_path, STABLE)
    feature(where)
    git = on_origin(FEATURE_BRANCH)
    assert bases.chosen(git, where, part()) == FEATURE_BRANCH
    git.remote_head.assert_called_once_with(where.checkout, FEATURE_BRANCH)


def test_a_recorded_base_stands_for_a_part_whose_feature_is_gone(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, STABLE)
    started = opened()
    started = replace(started, task=replace(started.task, part_of="gone"))
    git = on_origin()
    assert bases.chosen(git, where, started) == "main"
    git.remote_head.assert_not_called()


def test_a_part_whose_feature_is_not_there_is_refused(tmp_path: Path) -> None:
    where = workspace(tmp_path, STABLE)
    found = refused(where, part())
    assert found.why.startswith(f"{PART} is a part of {FEATURE}, and the record of")
    assert f"no task {FEATURE} here" in found.why
    assert found.fix.endswith(f"the owner drops {PART} with /lem drop {PART}")


def test_a_part_whose_feature_record_does_not_read_is_refused(tmp_path: Path) -> None:
    where = workspace(tmp_path, STABLE)
    feature(where)
    (where.state / "tasks" / FEATURE / "task.json").write_text("{")
    found = refused(where, part())
    assert "is no task record" in found.why
    assert found.fix.startswith(f"lem task show {FEATURE} names what is wrong")


@pytest.mark.parametrize("ended", ["landed", "dropped", "answered"])
def test_a_part_whose_feature_ended_is_refused(tmp_path: Path, ended: str) -> None:
    where = workspace(tmp_path, STABLE)
    feature(where, status=ended)
    found = refused(where, part())
    assert found.why == (
        f"{PART} is a part of {FEATURE}, which is {ended}, so nothing lands on its "
        "branch any more"
    )


def test_a_part_whose_feature_has_no_branch_on_origin_is_refused(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, STABLE)
    feature(where)
    found = refused(where, part(), on_origin())
    assert (
        found.why
        == f"{PART} is a part of {FEATURE}, and origin has no branch {FEATURE_BRANCH}, "
        "also after a fetch"
    )
    git = on_origin()
    refused(where, part(), git)
    git.fetch.assert_called_once_with(where.checkout)
    assert found.fix.startswith(f"push {FEATURE_BRANCH} to origin, then run the step")


def test_a_part_whose_feature_has_no_branch_yet_is_refused(tmp_path: Path) -> None:
    where = workspace(tmp_path, STABLE)
    feature(where, branch=None)
    found = refused(where, part())
    assert (
        found.why == f"{PART} is a part of {FEATURE}, and {FEATURE} has no branch yet"
    )


def test_the_world_of_a_part_reads_origin_at_its_features_branch(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, STABLE)
    feature(where)
    ports = Mock()
    ports.git = on_origin(FEATURE_BRANCH)
    ports.git.tree.return_value = TREE
    found = landing_world.origin(ports, where, part(branch=f"feat/{PART}"), MOMENT)
    assert (found.rules.base, found.base, found.base_tree) == (
        FEATURE_BRANCH,
        BASE,
        TREE,
    )


def test_a_part_whose_branch_git_has_not_seen_names_the_fetch(tmp_path: Path) -> None:
    where = workspace(tmp_path, STABLE)
    feature(where)
    git = on_origin()
    git.origin_url.return_value = None
    found = refused(where, part(), git)
    assert found.why.startswith(
        f"{PART} is a part of {FEATURE}, and git has not seen the branch "
        f"{FEATURE_BRANCH} on origin: This repository has no Git remote named origin."
    )
    assert (
        found.fix
        == f"git fetch origin brings {FEATURE_BRANCH}, then run the step again"
    )


def test_a_part_cut_on_another_machine_finds_its_features_branch_after_a_fetch(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {"README.md": b"one\n"})
    # another machine pushes the feature's branch, and this clone has not fetched it
    repo.outside_commit(FEATURE_BRANCH, {"FEATURE.md": b"the feature\n"})
    where = workspace(repo.checkout)
    feature(where)
    made(where, PART, status="building", part_of=FEATURE, shape=SHAPE)
    ran = lem("task", "worktree", PART, cwd=repo.checkout)
    assert ran.code == 0, ran
    assert (where.lem / "worktrees" / PART / "FEATURE.md").is_file()


@pytest.mark.parametrize("ended", ["landed", "dropped"])
def test_an_ended_part_takes_its_features_branch_when_the_feature_ended_too(
    tmp_path: Path, ended: str
) -> None:
    where = workspace(tmp_path, STABLE)
    feature(where, status="dropped")
    chosen = bases.chosen(on_origin(FEATURE_BRANCH), where, part(status=ended))
    assert chosen == FEATURE_BRANCH


@pytest.mark.parametrize("resumed", ["request", "breaker"])
def test_a_resumed_part_stays_a_part_of_its_feature(resumed: str) -> None:
    old = part(status="dropped", branch=f"feat/{PART}").task
    if resumed == "request":
        task = resumes.request_task(old, f"{PART}-2", f"feat/{PART}", MOMENT)
    else:
        task = resumes.breaker_task(old, f"{PART}-2", 1, MOMENT)
    assert (task.slug, task.part_of) == (f"{PART}-2", FEATURE)


def test_the_base_by_name_takes_the_recorded_one_with_no_look_at_git(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, STABLE)
    started = opened()
    started = replace(started, task=replace(started.task, part_of="gone"))
    assert bases.by_name(where, started) == "main"


def test_the_base_by_name_of_a_task_is_the_settings_and_of_a_part_its_features_branch(
    tmp_path: Path,
) -> None:
    where = workspace(tmp_path, STABLE)
    assert bases.by_name(where, record(status="building")) == "stable"
    feature(where)
    assert bases.by_name(where, part()) == FEATURE_BRANCH


@pytest.mark.parametrize("feature_branch", [None, "unread"])
def test_the_base_by_name_of_a_part_whose_feature_names_no_branch_is_empty(
    tmp_path: Path, feature_branch: str | None
) -> None:
    where = workspace(tmp_path, STABLE)
    feature(where, branch=None)
    if feature_branch == "unread":
        (where.state / "tasks" / FEATURE / "task.json").write_text("{")
    assert not bases.by_name(where, part())
