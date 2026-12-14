"""The review gets the list of every line the change removes, by file, and the pull request names
each file that lost a test (`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, criterion 4,
rule D and task 4).

`review_facts.gathered` keeps each removed line of the review's range by file (`removed`); one
function of `review_brief` writes every file beside a brief, the backlog's lists and
`reviews/removed-DIGEST.json`, and both `review_brief.published` and `early_brief.published` call
it, so that the path the inputs name (`Inputs.removed`) is a file that is there, for the review
and for the early read. The review judges each removed test as one entry of `bar` whose `what`
opens with `removed test`; the pull request's body has a closed fold with one line for each file
that lost a test, its count of removed tests and its reason, one of the body's parts under
GitHub's limit, and past `pr_removed_tests.SHOWN` files the count of the rest (must-fix 2 of
review 1). The line of a file of the lowered bars is a case of `test_bar.py`; the removed
lines of a range on real git are a contract case (`tests/contract/test_removed_lines.py`).
"""

from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.repo import write
from lem.app import wiring
from lem.app.landing import pr_size, pr_text
from lem.app.tasks import where
from lem.model.landing.propose_facts import Facts
from lem.ports.git_changes import Removed
from lem.records.landing.review import Named
from lem.store import tasks
from unit.landing.briefs import early_read, read_brief
from unit.landing.owner_word import hermetic
from unit.landing.proposals import FULL_NOTES, full, with_landing
from unit.landing.test_early_work_of_its_run import SLUG, TEAM, Shop
from unit.landing.test_short_body import body_of, fold_of, proposal_of
from unit.landing.worlds import BRANCH, REVIEWED, STARTED, task
from unit.task.spaces import workspace

if TYPE_CHECKING:
    import pytest

    from lem.records.record import Record

LOGIN = b"enabled = True\n"
TEST_LOGIN = b"def test_login():\n    assert login()\n"
FILES = {"login.py": LOGIN, "tests/test_login.py": TEST_LOGIN}


def opened(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> Shop:
    """The fast task fix-the-login, whose landing started, its branch at main's commit of
    `FILES`; the ports bound to git's model."""
    hermetic(monkeypatch)
    checkout = tmp_path / "shop"
    git = ModelGit.init(checkout, dict(FILES))
    space = workspace(checkout, TEAM)
    tasks.create(space.state, task(started=STARTED))
    worktree = where.worktree(space, SLUG)
    git.worktree_add(checkout, worktree, BRANCH, "main")
    base = git.tip(checkout, "refs/heads/main")
    assert base is not None
    monkeypatch.setattr(
        wiring, "bound", lambda _place: fake_ports(git, LocalForge(remote=git))
    )
    monkeypatch.chdir(tmp_path)
    return Shop(space=space, git=git, worktree=worktree, base=base, capsys=capsys)


def changed(place: Shop, files: dict[str, bytes | None]) -> None:
    """A commit of the builder's of `files` (None removes one), on record as the base step's
    tip."""
    write(place.worktree, files)
    made = place.git.commit(place.worktree, "fix: the login", tuple(files))
    assert isinstance(made, str), made
    place.based()


def removed_file(place: Shop, named: str | None) -> dict[str, Removed]:
    """The removed lines of the file the inputs name, by their file's path: a file of the
    task's folder `reviews/removed-DIGEST.json`, which is there."""
    assert named is not None
    path = Path(named) if Path(named).is_absolute() else place.folder / named
    assert path.parent == place.folder / "reviews", path
    assert path.name.startswith("removed-"), path
    found = msgspec.json.decode(path.read_bytes(), type=tuple[Removed, ...])
    return {one.path: one for one in found}


def holds(lines: tuple[str, ...], text: str) -> bool:
    """Whether one of `lines` holds `text`."""
    return any(text in line for line in lines)


# ---- criterion 4: the review and the early read get the list of removed lines ----


def test_the_review_and_the_early_read_name_a_file_of_each_removed_line(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    place = opened(tmp_path, monkeypatch, capsys)
    changed(place, {"tests/test_login.py": None, "login.py": b"enabled = False\n"})
    # the early read's own publish writes the file its inputs name
    early = removed_file(place, early_read(place).inputs.removed)
    found = removed_file(place, read_brief(place).inputs.removed)
    assert early == found
    assert set(found) == {"tests/test_login.py", "login.py"}
    for line in TEST_LOGIN.decode().splitlines():
        assert holds(found["tests/test_login.py"].lines, line), line
    assert holds(found["login.py"].lines, "enabled = True")
    assert not holds(found["login.py"].lines, "enabled = False")


# ---- criterion 4: the body names each file that lost a test ----

DATES = "tests/unit/test_dates.py"
EXPORT = "tests/unit/test_export.py"
# Two removed tests of one file, the review holding the first and not the second, and a skip in
# another file, which lost no test.
LEAP = Named(
    name=DATES,
    what="removed test `test_leap_day`",
    reason="another case reads the leap day.",
    holds=True,
    why="the case of the calendar reads the leap day",
)
ROWS = Named(
    name=DATES,
    what="removed test `test_rows` row `mon`",
    reason="the parser of the weekday is gone.",
    holds=False,
    why="the import still reads each weekday",
)
SKIP = Named(
    name=EXPORT,
    line=12,
    what="a test of the empty export is marked to skip",
    reason="the export moved to the worker.",
    holds=False,
    why="the board still exports an empty list",
)


def reviewed(*lowered: Named) -> Record:
    """A task on the standard track whose one review lists `lowered`."""
    return with_landing(full(), reviews=(replace(REVIEWED, lowered=lowered),))


def openings(record: Record, facts: Facts) -> set[str]:
    """The first line of each fold of the body."""
    lines = body_of(record, facts).splitlines()
    return {line for line in lines if line.startswith("<details")}


def named_parts(record: Record, facts: Facts) -> set[str]:
    """The names of the body's parts, as a refusal of its size names them."""
    return set(dict(pr_text.parts(record, proposal_of(record, facts), facts)))


def test_the_body_has_one_line_for_each_file_that_lost_a_test() -> None:
    facts = Facts(notes=FULL_NOTES)
    record, before = reviewed(LEAP, ROWS, SKIP), reviewed(SKIP)
    [fold] = openings(record, facts) - openings(before, facts)
    inside = fold_of(body_of(record, facts).splitlines(), fold)
    [line] = [one for one in inside if DATES in one]
    assert "2" in line
    # its reason: the entry `Group.shown` gives, the first one the review does not hold
    assert ROWS.why in line or "the parser of the weekday is gone" in line
    assert [one for one in inside if EXPORT in one] == []
    assert len(named_parts(record, facts) - named_parts(before, facts)) == 1


# ---- must-fix 2 of review 1: the fold of a branch that deletes tests in many files ----

# A builder's reason and a review's sentence of the length one line of the fold can carry: some
# 180 characters each (review 1's estimate of a line is 350 to 430 characters).
LONG_REASON = (
    "the case read the old parser of the weekday, which the change removes with its module; "
    "the new parser has its own cases in tests/unit/dates, which read each weekday and each row"
)
LONG_WHY = (
    "the new cases of the parser read each weekday and each row the removed case read, and no "
    "code that the removed case called is left in the change, so the case has no work left"
)
# The files of the cut of 2026-12-08, each with one removed test whose reason the review holds.
CUT = 168


def test_a_body_of_168_files_that_lost_a_test_stays_under_github_s_limit() -> None:
    facts = Facts(notes=FULL_NOTES)
    lowered = tuple(
        Named(
            name=f"tests/unit/area_{number:03d}/test_weekday_parser.py",
            what=f"removed test `test_weekday_row_{number:03d}`",
            reason=LONG_REASON,
            holds=True,
            why=LONG_WHY,
        )
        for number in range(CUT)
    )
    record = reviewed(*lowered)
    body = body_of(record, facts)
    assert not pr_size.over(body), len(body)
    [fold] = openings(record, facts) - openings(reviewed(), facts)
    inside = fold_of(body.splitlines(), fold)
    # each file left out of the fold is counted on its last line
    shown = [line for line in inside if "test_weekday_parser.py" in line]
    assert str(CUT - len(shown)) in inside[-1]
