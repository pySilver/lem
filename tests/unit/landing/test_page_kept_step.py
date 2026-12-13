"""After a builder's repair of a conflict, the step `explainer` gives the page's builder the old
page, and `--made` keeps what it named in the page record, which Lem 0.4.31 still reads
(`app/landing/explainer_repaired.py`, `app/landing/explainer_round.py`,
`app/landing/explainer_end.py`, `records/landing/explainer.Page`,
`docs/plans/2026-12-12-repair-page-keeps-what-did-not-change.md`, task 2, criteria 1, 3 and 7).

The world is criterion 1's case, pull request 412: the base moved from `OLD_BASE` to the commit
"feat(export): a date column", which touched the export and its test, the change of the old tip
touched both too, and a builder's resolution of the conflict in both is the tip now. The facts
the rule reads come from the record, the task's folder and git (`fakes.git.ModelGit`), as the
step gathers them; the rule itself is `test_page_kept.py`'s.
"""

from datetime import timedelta
from functools import partial
from pathlib import Path
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.app import wiring
from lem.app.landing import (
    explainer_end,
    explainer_files,
    explainer_given,
    explainer_held,
    explainer_inputs,
    explainer_kept,
    explainer_repaired,
    explainer_round,
    pr_page,
)
from lem.app.landing.explainer_page import Ended
from lem.model.landing import explainer, page_stands
from lem.model.task import explainer_fold
from lem.records.landing.explainer import Page
from lem.records.landing.start import Based, Resolution
from unit.landing.kept_facts import CRITERIA, EXPORT, EXPORT_TEST, GIFT_TEST
from unit.landing.page_facts import NOTES
from unit.landing.page_landing import HTML, opened, seen_at
from unit.landing.test_page_stands import KEYS_BEFORE, WRITTEN_BEFORE, PageBefore
from unit.landing.test_page_stands_fresh import drafted
from unit.landing.worlds import CHECKED, PREPARED, PROPOSED, REVIEWED, task

if TYPE_CHECKING:
    from collections.abc import Callable

    import pytest

    from lem.records.record import Record
    from lem.store import places

# The landing's round of the page after the repair, and the round of the old page.
ROUND = 2
OLD_ROUND = 1
# The old page, made before the review of the repair.
MADE_AT = MOMENT - timedelta(hours=1)
OLD_MARKDOWN = (
    "# The change of fix-the-login\n\nGreen.\n\nChecks: 6 commands passed\n\n"
    "3. The export names each note's order.\n"
)
# What a rebase with a conflict says to the rule of a page that stands.
CONFLICT = page_stands.Fresh(cause="tree")
# The base's own test of its date column, a file the change never touched.
DATES_TEST = "tests/unit/test_dates.py"


class Repaired(msgspec.Struct, frozen=True, kw_only=True):
    """The commits of criterion 1's case: the base the old proposal's checks ran on, the old tip
    on it, the base's commit that touched the export and its test, and the builder's resolution
    of the conflict on that base."""

    old_base: str
    old: str
    base: str
    tip: str


def repaired_in(git: ModelGit) -> Repaired:
    """The commits of criterion 1's case in `git`."""
    old_base = git.branches["main"]
    first = git.objects[old_base].tree
    old = git.store(
        first
        | {EXPORT: b"rows\ngift\n", EXPORT_TEST: b"rows\ngift\n", GIFT_TEST: b"gift\n"},
        (old_base,),
        "feat(export): a gift note",
    )
    dated = first | {EXPORT: b"date\nrows\n", EXPORT_TEST: b"date\nrows\n"}
    base = git.store(dated, (old_base,), "feat(export): a date column")
    tip = git.store(
        dated
        | {
            EXPORT: b"date\nrows\ngift\n",
            EXPORT_TEST: b"date\nrows\ngift\n",
            GIFT_TEST: b"gift\n",
        },
        (base,),
        "feat(export): a gift note",
    )
    return Repaired(old_base=old_base, old=old, base=base, tip=tip)


def edited_in(git: ModelGit) -> Repaired:
    """The commits of the review's case of a builder's own edit: the base adds the date column in
    the export and its own test in another file, so git stops on the export only, and the builder
    also edits the export's test, which the base never touched, so that the checks pass."""
    old_base = git.branches["main"]
    first = git.objects[old_base].tree
    old = git.store(
        first
        | {EXPORT: b"rows\ngift\n", EXPORT_TEST: b"rows\ngift\n", GIFT_TEST: b"gift\n"},
        (old_base,),
        "feat(export): a gift note",
    )
    dated = first | {EXPORT: b"date\nrows\n", DATES_TEST: b"date\n"}
    base = git.store(dated, (old_base,), "feat(export): a date column")
    tip = git.store(
        dated
        | {
            EXPORT: b"date\nrows\ngift\n",
            EXPORT_TEST: b"date\nrows\ngift\n",
            GIFT_TEST: b"gift\n",
        },
        (base,),
        "feat(export): a gift note",
    )
    return Repaired(old_base=old_base, old=old, base=base, tip=tip)


def base_test_edited_in(git: ModelGit) -> Repaired:
    """The commits of review 2's case of a builder's own edit of a file the base touched: the base
    adds the date column in the export and its own test of it, git stops on the export only, and
    the builder also edits the base's test so that the checks pass."""
    old_base = git.branches["main"]
    first = git.objects[old_base].tree
    old = git.store(
        first
        | {EXPORT: b"rows\ngift\n", EXPORT_TEST: b"rows\ngift\n", GIFT_TEST: b"gift\n"},
        (old_base,),
        "feat(export): a gift note",
    )
    dated = first | {EXPORT: b"date\nrows\n", DATES_TEST: b"date\n"}
    base = git.store(dated, (old_base,), "feat(export): a date column")
    tip = git.store(
        dated
        | {
            EXPORT: b"date\nrows\ngift\n",
            EXPORT_TEST: b"rows\ngift\n",
            GIFT_TEST: b"gift\n",
            DATES_TEST: b"date\ngift\n",
        },
        (base,),
        "feat(export): a gift note",
    )
    return Repaired(old_base=old_base, old=old, base=base, tip=tip)


def record_of(
    commits: Repaired, files: tuple[str, ...] = (EXPORT, EXPORT_TEST)
) -> Record:
    """The task in its landing's second round: proposed at the old tip, its conflict with the
    new base in `files` repaired by a builder, the checks passed on the tip now, and a review of
    the repair after the old page."""
    made = task("landing", **PREPARED)
    criteria = replace(made.task.criteria, criteria=CRITERIA)
    landing = made.landing
    assert landing is not None
    tip = commits.tip
    return replace(
        made,
        task=replace(made.task, criteria=criteria),
        landing=replace(
            landing,
            round=ROUND,
            based=Based(
                tip=tip, base=commits.base, before=commits.old, carried=False, at=MOMENT
            ),
            checked=replace(CHECKED, tip=tip, base=commits.base),
            reviews=(replace(REVIEWED, tip=tip, at=MOMENT),),
            proposed=replace(PROPOSED, tip=commits.old, base=commits.old_base),
            resolution=Resolution(
                files=files,
                before=commits.old,
                after=tip,
                base=commits.base,
            ),
        ),
    )


def old_page(folder: Path, record: Record, old: str) -> None:
    """The page a builder made for the old tip in the first round, with its Markdown version,
    and the lines and the notes it was made from, kept beside it as `--made` keeps them; the
    lines read as the lines now, word for word."""
    explainer_files.written(
        folder, Page(tip=old, made=True, at=MADE_AT, round=OLD_ROUND)
    )
    page = explainer_files.page_path(folder, old)
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(
        explainer_fold.folded(HTML.format(""), OLD_MARKDOWN), encoding="utf-8"
    )
    explainer_kept.kept(folder / explainer_inputs.NOTES, NOTES)
    lines = explainer_given.text_of(record, "agent", ())
    explainer_kept.keep(folder, old, OLD_ROUND, lines)


def repaired_world(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    made: Callable[[ModelGit], Repaired] = repaired_in,
    files: tuple[str, ...] = (EXPORT, EXPORT_TEST),
) -> tuple[places.Workspace, Repaired, explainer_round.Seen]:
    """Criterion 1's case up to the step, or the commits `made` makes with git's stops in
    `files`: the workspace, the commits, and what the step reads with the worktree at the tip
    now."""
    space = opened(tmp_path)
    git = ModelGit.init(
        tmp_path / "repo",
        {EXPORT: b"rows\n", EXPORT_TEST: b"rows\n", "README.md": b"The shop.\n"},
    )
    monkeypatch.setattr(
        wiring, "bound", lambda _place: fake_ports(git, LocalForge(remote=git))
    )
    commits = made(git)
    record = record_of(commits, files)
    seen = seen_at(space, record, commits.tip)
    return space, commits, seen


def stepped(space: places.Workspace, seen: explainer_round.Seen) -> dict[str, object]:
    """The builder's brief of the step `explainer`, wired as `lem land explainer` wires it, where
    no page stands after the rebase's conflict."""
    told = explainer_round.owed_envelope(
        seen,
        explainer_round.green_now,
        lambda _: CONFLICT,
        partial(explainer_repaired.briefed, space, seen),
    )
    assert told.outcome is not None
    return msgspec.json.decode(told.outcome)


def made_by_builder(seen: explainer_round.Seen) -> Page:
    """`lem land explainer --made` of the builder's page of the tip now."""
    tip = seen.tip
    assert tip is not None
    lines = explainer_held.held_lines(seen.record, ())
    given = Ended(tip=tip, drafts=drafted(seen.folder, tip, lines))
    return explainer_end.ended(
        seen, given, ROUND, explainer_round.green_now, lambda _: CONFLICT
    )


def test_criterion_1_the_builder_starts_from_the_old_page_and_makes_again_what_the_repair_touched(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    space, commits, seen = repaired_world(tmp_path, monkeypatch)
    old_page(seen.folder, seen.record, commits.old)
    said = stepped(space, seen)
    assert said["kept"] == commits.old
    kept_page = said["kept_page"]
    assert isinstance(kept_page, str)
    assert explainer_kept.text_of(Path(kept_page)) == OLD_MARKDOWN
    assert said["conflict"] == [EXPORT, EXPORT_TEST]
    # the parts to make again: the proof of criterion 3, whose test file the repair changed,
    # what is still open, since a review of the repair came after the old page, Today and
    # After, the files, and the part on the repair; each other part is copied
    brief = explainer_repaired.brief_of(seen.folder, commits.tip)
    assert brief is not None
    assert (brief.kept_from, brief.round, brief.criteria, brief.conflict) == (
        commits.old,
        ROUND,
        (3,),
        (EXPORT, EXPORT_TEST),
    )
    assert frozenset(brief.remade) == {"repair", "open", "today", "files"}
    # the base's commits that touched the conflict files since the old base
    base_log = said["base_log"]
    assert isinstance(base_log, str)
    assert f"{commits.old_base}..{commits.base}" in base_log
    assert EXPORT in base_log and EXPORT_TEST in base_log
    # `--made` keeps in the page record the page it started from and what it made again
    made = made_by_builder(seen)
    assert explainer_files.page_of(seen.folder, commits.tip, MOMENT) == made
    assert (made.kept_from, made.remade_criteria, made.conflict) == (
        commits.old,
        (3,),
        (EXPORT, EXPORT_TEST),
    )
    assert frozenset(made.remade or ()) == {"repair", "open", "today", "files"}


def test_criterion_2_a_test_file_the_builder_edited_beyond_the_conflict_makes_its_proof_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Git stopped on the export only, and the builder also edited the export's test, which the
    # base never touched: the proof of criterion 3, word for word the same, is made again, and
    # "The repair" is written on both files, while the conflict stays the export alone.
    space, commits, seen = repaired_world(tmp_path, monkeypatch, edited_in, (EXPORT,))
    old_page(seen.folder, seen.record, commits.old)
    said = stepped(space, seen)
    brief = explainer_repaired.brief_of(seen.folder, commits.tip)
    assert brief is not None
    assert (brief.criteria, brief.conflict) == ((3,), (EXPORT,))
    assert said["edited"] == [EXPORT_TEST]
    range_diff = said["range_diff"]
    assert isinstance(range_diff, str)
    assert EXPORT_TEST in range_diff


def test_criterion_3_the_repair_names_a_file_of_the_base_the_builder_edited_beyond_the_conflict(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Git stopped on the export only, and the builder also edited the base's own test of the
    # date column: "The repair" is written on both files, while the conflict stays the export.
    space, commits, seen = repaired_world(
        tmp_path, monkeypatch, base_test_edited_in, (EXPORT,)
    )
    old_page(seen.folder, seen.record, commits.old)
    said = stepped(space, seen)
    assert said["conflict"] == [EXPORT]
    assert said["edited"] == [DATES_TEST]
    range_diff = said["range_diff"]
    assert isinstance(range_diff, str)
    assert DATES_TEST in range_diff


def test_criterion_7_a_page_of_lem_0_4_31_reads_and_lem_0_4_31_reads_a_page_kept_now(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    space, commits, seen = repaired_world(tmp_path / "before", monkeypatch)
    folder = seen.folder
    # the page record of the old tip as Lem 0.4.31 wrote it, with no kept copy of its lines:
    # it reads, and the builder makes the whole page, whose record has none of the new keys
    path = folder / explainer_files.named(commits.old, explainer.RECORD)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(msgspec.json.encode(WRITTEN_BEFORE | {"tip": commits.old}))
    said = stepped(space, seen)
    assert said.get("kept") is None
    assert explainer_repaired.brief_of(folder, commits.tip) is None
    whole = made_by_builder(seen)
    assert (whole.kept_from, whole.remade, whole.remade_criteria, whole.conflict) == (
        None,
        None,
        None,
        None,
    )
    assert pr_page.line_of(whole) is None
    # a page this release makes from the old page: Lem 0.4.31 reads it as a made page of its
    # own tip in its round, past the new keys
    space, commits, seen = repaired_world(tmp_path / "now", monkeypatch)
    folder = seen.folder
    old_page(folder, seen.record, commits.old)
    stepped(space, seen)
    made = made_by_builder(seen)
    assert made.kept_from == commits.old
    written = (
        folder / explainer_files.named(commits.tip, explainer.RECORD)
    ).read_bytes()
    assert msgspec.json.decode(written).keys() >= KEYS_BEFORE
    read = msgspec.json.decode(written, type=PageBefore)
    assert (read.tip, read.made, read.round) == (commits.tip, True, ROUND)
