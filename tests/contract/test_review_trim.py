"""Criterion 5 of docs/plans/2026-12-11-tests-only-for-a-break-worth-catching.md, on real git in a
throwaway repository: the review names a test the branch adds for a criterion out of reach
(`out_of_reach` of its record, a key the release before reads past), and it covers the one
commit after its tip that only deletes that test and puts `- no test:` in the place of its line,
so that the request needs no new round. A commit that also adds a line, or that also deletes an
older test, is no trim, and the review that is due is the usual one. Real git and the world the
landing gathers (`app/landing/world.py::gather`), since git's proof of the commit
(`app/landing/trim_carry.py`) is what decides the cover."""

from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.repo import RealRepo, git_env, run_git, write
from fakes.terminal import FakeTerminal
from lem.adapters import git_cli
from lem.app import wiring
from lem.app.landing.world import gather
from lem.app.tasks import where
from lem.model.landing import review, review_due
from lem.model.landing.review_said import Said
from lem.model.landing.world import Due, Held
from lem.ports.place import Place
from lem.records.base import Frozen
from lem.records.landing.review import Reviewed
from lem.records.work import Plan
from lem.store import tasks
from unit.landing.worlds import BRANCH, MOMENT, PREPARED, REVIEWED, task, world
from unit.task.spaces import SETTINGS, workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.records.record import Record

PLAN = "docs/plans/2026-12-11-the-card.md"
CASES = "tests/test_card.py"
OLDER = "def test_a_merge_waits_for_the_owner():\n    assert True\n"
ADDED = "def test_the_title_is_whole():\n    assert True\n"
CRITERIA = (
    "# The card\n\n## Acceptance criteria\n\n"
    "1. A merge waits for the owner's word.\n"
    f"   - test: `pytest {CASES}` in `{CASES}`\n"
    "2. The card shows its title whole.\n"
    f"   - test: `pytest {CASES}` in `{CASES}`\n"
    "\n## Tasks\n\n1. The card.\n"
)
NO_TEST = (
    "   - no test: a layout of the board, no topic; the pictures before and after\n"
)
TRIMMED_PLAN = CRITERIA.replace(
    f"whole.\n   - test: `pytest {CASES}` in `{CASES}`\n", f"whole.\n{NO_TEST}"
)
NAMED = [{"criterion": 2, "file": CASES, "test": "test_the_title_is_whole"}]
# `Reviewed` as the release before reads it: every key of this release's but `out_of_reach`.
BEFORE = msgspec.defstruct(
    "ReviewedBefore",
    [
        (field.name, field.type)
        if field.required
        else (field.name, field.type, field.default)
        for field in msgspec.structs.fields(Reviewed)
        if field.name != "out_of_reach"
    ],
    bases=(Frozen,),
    kw_only=True,
    frozen=True,
)


def planned(record: Record) -> Record:
    return replace(record, task=replace(record.task, plan=Plan(path=PLAN, tasks=1)))


def stored(tip: str) -> Reviewed:
    """The review of `tip` as the task's record keeps it, its tests out of reach among it."""
    body = msgspec.to_builtins(replace(REVIEWED, tip=tip))
    body["out_of_reach"] = NAMED
    return msgspec.json.decode(msgspec.json.encode(body), type=Reviewed)


def recorded(tip: str) -> Reviewed:
    """The review of `tip` as `read --record` takes its JSON: a read with no must-fix, which
    names the test of criterion 2 out of reach."""
    body = {
        "attempt": 1,
        "tip": tip,
        "kind": "read",
        "answered": ["claude"],
        "must_fix": 0,
        "must": [],
        "bar": [],
        "careful": False,
        "careful_why": "it reaches no topic",
        "out_of_reach": NAMED,
    }
    said = msgspec.json.decode(msgspec.json.encode(body), type=Said)
    fresh = planned(task(**{**PREPARED, "reviews": (), "filed": ()}))
    made = review.decide(fresh, world(tip=tip), said, review_due.Facts())
    assert isinstance(made, Reviewed), made
    return made


def ports_of(repo: RealRepo, home: Path) -> wiring.Ports:
    """Real git over the repository, and the forge over its origin."""
    place = Place(checkout=repo.checkout, home=home, environ=git_env())
    return wiring.Ports(
        git=git_cli.bind(place),
        forge=LocalForge(remote=repo),
        terminal=FakeTerminal(),
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )


@pytest.mark.parametrize(
    ("original", "before", "expected"),
    [
        pytest.param(CASES, OLDER, Held, id="branch-added-the-test"),
        pytest.param(CASES, f"{OLDER}\n\n{ADDED}", Due, id="base-held-the-named-test"),
        pytest.param(
            "tests/test_before.py", f"{OLDER}\n\n{ADDED}", Due, id="renamed-base-file"
        ),
    ],
)
def test_the_review_covers_the_commit_that_only_deletes_the_test_it_named(
    tmp_path: Path, original: str, before: str, expected: type[Held | Due]
) -> None:
    base = {".lem/settings.toml": SETTINGS.encode(), original: before.encode()}
    repo = RealRepo.init(tmp_path / "repo", base)
    space = workspace(repo.checkout)
    record = planned(task(**{**PREPARED, "filed": ()}))
    worktree = where.worktree(space, record.task.slug)
    run_git(repo.checkout, "worktree", "add", "--quiet", "-b", BRANCH, str(worktree))
    if original != CASES:
        run_git(worktree, "mv", original, CASES)
    write(worktree, {CASES: f"{OLDER}\n\n{ADDED}".encode(), PLAN: CRITERIA.encode()})
    run_git(worktree, "add", "--all")
    run_git(worktree, "commit", "--quiet", "--message", "feat: the card")
    reviewed_tip = run_git(worktree, "rev-parse", "HEAD")
    landing = record.landing
    assert landing is not None
    record = replace(record, landing=replace(landing, reviews=(stored(reviewed_tip),)))
    tasks.create(space.state, record)
    ports = ports_of(repo, tmp_path / "home")
    trims: dict[str, dict[str, bytes | None]] = {
        "only the named test": {CASES: OLDER.encode(), PLAN: TRIMMED_PLAN.encode()},
        "and a line": {
            CASES: f"import os\n\n\n{OLDER}".encode(),
            PLAN: TRIMMED_PLAN.encode(),
        },
        "and an older test": {CASES: None, PLAN: TRIMMED_PLAN.encode()},
    }
    held: dict[str, Held | Due] = {}
    for name, files in trims.items():
        run_git(worktree, "reset", "--quiet", "--hard", reviewed_tip)
        write(worktree, files)
        run_git(worktree, "add", "--all")
        run_git(worktree, "commit", "--quiet", "--message", "test: the repair")
        seen = gather(ports, space, record, MOMENT, fetch=False)
        held[name] = review.holds(record, seen)
    result = held["only the named test"]
    assert isinstance(result, expected), held
    if isinstance(result, Due):
        assert result.step == "read"
    for name in ("and a line", "and an older test"):
        found = held[name]
        assert isinstance(found, Due), (name, found)
        assert found.step == "read", (name, found)

    # `read --record` takes the key from the review's JSON into the task's record.
    made = recorded(reviewed_tip)
    assert made.out_of_reach == stored(reviewed_tip).out_of_reach
    # The release before reads the record past its new key, and finds each old key as it was.
    new = msgspec.json.decode(msgspec.json.encode(made), type=dict[str, object])
    old_form = msgspec.json.encode(replace(made, out_of_reach=()))
    old = msgspec.json.decode(old_form, type=dict[str, object])
    assert set(new) - set(old) == {"out_of_reach"}
    assert {key: new[key] for key in old} == old
    read_before = msgspec.json.decode(msgspec.json.encode(made), type=BEFORE)
    assert read_before == msgspec.json.decode(old_form, type=BEFORE)
