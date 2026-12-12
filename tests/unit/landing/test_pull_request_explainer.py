"""Each pull request gets its explainer page and its picture before it opens (task 4 of
`docs/plans/2026-12-07-explainer-at-each-approval.md`, criteria 4 and 10): the row `explainer`
between the filing and the proposal (`model/landing/explainer_row.py`); `lem land explainer` while
the landing prepares, which names the builder with inputs that need no pull request, keeps the
page, its picture and its round, and blocks the task after a second give-up
(`app/landing/explainer_round.py`); and the one picture comment on the pull request, found by its
marker (`app/landing/propose_picture.py`).

Each moment comes from the kernel's clock."""

import io
from datetime import timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace
from PIL import Image

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from lem.app.landing import (
    explainer_end,
    explainer_files,
    explainer_made,
    explainer_page,
    explainer_picture,
    explainer_round,
    explainer_told,
    explainer_world,
    frame,
    propose_picture,
)
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.landing import (
    explainer,
    explainer_row,
    filing,
    phases,
    propose,
    start,
)
from lem.model.landing.world import Due, Held
from lem.ports.faults import Unanswered
from lem.ports.forge_comment import Comment
from lem.ports.forge_facts import Pull
from lem.records.holds import Blocked
from lem.records.landing.explainer import Page
from lem.store import places, tasks
from unit.landing.worlds import (
    BASE,
    BRANCH,
    OTHER,
    PREPARED,
    REVIEWED,
    STARTED,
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
PAGE = "<!DOCTYPE html>\n<html><body><main>The change</main></body></html>\n"
MARKDOWN = "# The change of fix-the-login\n"
# The end of a page as Lem 0.4.26 wrote it: no round.
OLD_PAGE = f'{{"tip":"{TIP}","made":true,"at":"2026-12-07T10:00:00Z"}}'


def png() -> bytes:
    """A small PNG picture, as `take-screenshot` writes one."""
    kept = io.BytesIO()
    Image.new("RGB", (8, 4), "white").save(kept, "PNG")
    return kept.getvalue()


def landed(tmp_path: Path) -> tuple[places.Workspace, Record]:
    """A workspace with a task whose review and filing hold, in its landing."""
    space = workspace(tmp_path)
    made = task(**PREPARED)
    assert made.landing is not None
    reviewed = replace(REVIEWED, review="reviews/review-1.md")
    landing = replace(made.landing, reviews=(reviewed,))
    record = tasks.create(space.state, replace(made, landing=landing))
    return space, record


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
    folder: Path, tip: str = TIP, picture: bytes = b""
) -> explainer_made.Drafts:
    """The builder's three drafts of the page of `tip`, where the command names them."""
    found = explainer_made.drafts_of(folder, tip)
    assert found.picture is not None
    found.page.parent.mkdir(parents=True, exist_ok=True)
    found.page.write_text(PAGE, encoding="utf-8")
    found.markdown.write_text(MARKDOWN, encoding="utf-8")
    found.picture.write_bytes(picture or png())
    return found


def made_in(space: places.Workspace, landing_round: int = 1) -> Page:
    """The builder's end, made, of the page of `TIP` in `landing_round`."""
    seen = seen_of(space)
    given = explainer_page.Ended(tip=TIP, drafts=drafted(seen.folder))
    return explainer_end.ended(seen, given, landing_round)


# ---- the row ----


def test_criterion_4_the_page_is_a_row_after_the_filing_and_before_the_proposal() -> (
    None
):
    record = task(**PREPARED)
    assert phases.due(record, world(explained=None)).step == "explainer"
    assert phases.due(record, world(explained=1)).step == "propose"
    found = propose.holds(record, world(explained=None))
    assert isinstance(found, Due)
    assert found.step == "explainer"
    assert isinstance(filing.holds(record, world(explained=None)), Held)


def test_criterion_4_a_new_round_on_the_same_tip_makes_its_page_due_again() -> None:
    started = replace(STARTED, round=2)
    record = task(**{**PREPARED, "round": 2, "started": started})
    found = phases.due(record, world(explained=1))
    assert found.step == "explainer"
    assert "round 2" in found.why


@pytest.mark.parametrize(
    ("page", "tip", "picture", "found"),
    [
        (Page(tip=TIP, made=True, at=NOW, round=1), TIP, True, 1),
        (Page(tip=TIP, made=True, at=NOW, round=1), TIP, False, None),
        (Page(tip=TIP, made=True, at=NOW, round=1), OTHER, True, None),
        (Page(tip=TIP, made=False, why="x", at=NOW, round=1), TIP, True, None),
        (Page(tip=TIP, made=True, at=NOW), TIP, True, None),
        (None, TIP, True, None),
    ],
    ids=["made", "no picture", "another tip", "given up", "of lem 0.4.26", "none"],
)
def test_the_round_of_a_page_counts_only_made_for_the_tip_with_its_picture(
    page: Page | None, tip: str, *, picture: bool, found: int | None
) -> None:
    assert explainer_row.explained(page, tip, picture=picture) == found


def test_criterion_10_a_page_of_lem_0_4_26_owes_the_next_proposal_a_page_of_its_own(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    folder = places.task_folder(space.state, record.task.slug)
    kept = folder / explainer_files.named(TIP, explainer.RECORD)
    kept.parent.mkdir(parents=True)
    kept.write_text(OLD_PAGE, encoding="utf-8")
    explainer_files.page_path(folder, TIP).write_text(PAGE, encoding="utf-8")
    explainer_picture.picture_path(folder, TIP).write_bytes(png())
    found = explainer_world.gathered(
        space.state, "fix-the-login", world(explained=None)
    )
    assert found.explained is None
    assert phases.due(record, found).step == "explainer"


# ---- lem land explainer while the landing prepares ----


def test_the_builder_is_named_with_inputs_that_need_no_pull_request(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    folder = places.task_folder(space.state, record.task.slug)
    (folder / "criteria.md").write_text("1. The login works.\n", encoding="utf-8")
    (folder / "report.md").write_text("# Report\n", encoding="utf-8")
    seen = seen_of(space)
    said = explainer_round.told(seen)
    drafts = explainer_made.drafts_of(folder, TIP)
    assert (said.owed, said.tip, said.round, said.base) == (True, TIP, 1, BASE)
    assert said.pull is None
    assert said.review == str(folder / "reviews" / "review-1.md")
    assert said.criteria == str(folder / "criteria.md")
    assert said.report == str(folder / "report.md")
    following = explainer_round.owed_envelope(seen).following
    assert following is not None
    assert (following.act, following.job) == ("spawn", "the explainer page")
    assert following.command == (
        f"lem land explainer fix-the-login --tip {TIP} --round 1 --made --page "
        f"{drafts.page} --markdown {drafts.markdown} --picture {drafts.picture}"
    )
    assert str(drafts.picture) in following.paths
    assert str(folder / "criteria.md") in following.paths


def test_criterion_4_made_keeps_the_page_its_picture_and_round_and_the_row_holds(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    written = made_in(space)
    folder = places.task_folder(space.state, record.task.slug)
    assert (written.made, written.round) == (True, 1)
    assert explainer_picture.picture_path(folder, TIP).read_bytes() == png()
    assert explainer_files.page_path(folder, TIP).is_file()
    found = explainer_world.gathered(
        space.state, "fix-the-login", world(explained=None)
    )
    assert found.explained == 1
    assert phases.due(record, found).step == "propose"
    said = explainer_round.told(seen_of(space))
    assert (said.owed, said.why) == (
        False,
        f"the page and the picture of {TIP} are made in round 1",
    )


@pytest.mark.parametrize(
    ("tip", "landing_round", "picture"),
    [(OTHER, 1, True), (TIP, 2, True), (TIP, None, True), (TIP, 1, False)],
    ids=["another tip", "another round", "no round", "no picture"],
)
def test_an_end_of_another_tip_or_round_or_with_no_picture_writes_nothing(
    tmp_path: Path, tip: str, landing_round: int | None, *, picture: bool
) -> None:
    space, record = landed(tmp_path)
    seen = seen_of(space)
    drafts = drafted(seen.folder, tip)
    if not picture:
        drafts = replace(drafts, picture=None)
    with pytest.raises(Refusal) as caught:
        explainer_end.ended(
            seen, explainer_page.Ended(tip=tip, drafts=drafts), landing_round
        )
    assert caught.value.code == explainer_end.CODE
    folder = places.task_folder(space.state, record.task.slug)
    assert not (folder / explainer.FOLDER).exists()


def test_a_picture_that_is_no_png_is_refused_and_nothing_is_written(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    seen = seen_of(space)
    drafts = drafted(seen.folder, picture=b"<svg/>")
    with pytest.raises(Refusal) as caught:
        explainer_end.ended(seen, explainer_page.Ended(tip=TIP, drafts=drafts), 1)
    assert caught.value.code == explainer_made.CODE
    assert not (
        places.task_folder(space.state, record.task.slug) / explainer.FOLDER
    ).exists()


def test_a_second_give_up_holds_the_task_blocked_and_the_landing_stops(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    gave_up = explainer_page.Ended(tip=TIP, why="Google Chrome is not in /Applications")
    explainer_end.ended(seen_of(space), gave_up, 1)
    first = tasks.read(space.state, record.task.slug)
    assert first.task.hold is None
    assert phases.due(first, world(explained=None)).step == "explainer"
    explainer_end.ended(seen_of(space), gave_up, 1)
    second = tasks.read(space.state, record.task.slug)
    hold = second.task.hold
    assert isinstance(hold, Blocked)
    assert second.task.status == "ready"
    assert "Google Chrome is not in /Applications" in hold.why
    assert "lem doctor" in hold.fix
    assert 'lem task move fix-the-login ready --line "go on"' in hold.fix
    assert phases.due(second, world()).step == "start"
    assert isinstance(start.entry(second, conflicting=False), Refusal)
    said = explainer_told.round_envelope(
        "fix-the-login", Page(tip=TIP, made=False, at=NOW), second
    )
    assert said.following is not None
    assert said.following.act == "wait"


def test_with_no_skill_no_builder_starts_and_the_give_up_blocks_at_once(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    following = explainer_round.owed_envelope(seen_of(space, skill=False)).following
    assert following is not None
    assert following.act == "run"
    assert following.command == (
        f"lem land explainer fix-the-login --tip {TIP} --round 1 --missing "
        f'"{explainer.NOT_INSTALLED}"'
    )
    gave_up = explainer_page.Ended(tip=TIP, why=explainer.NOT_INSTALLED)
    explainer_end.ended(seen_of(space, skill=False), gave_up, 1)
    hold = tasks.read(space.state, record.task.slug).task.hold
    assert isinstance(hold, Blocked)
    assert explainer.NOT_INSTALLED in hold.why


def test_after_the_go_on_the_builder_has_one_more_try_before_the_next_block(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    missing = explainer_page.Ended(tip=TIP, why=explainer.NOT_INSTALLED)
    explainer_end.ended(seen_of(space, skill=False), missing, 1)
    blocked = tasks.read(space.state, record.task.slug)
    assert isinstance(blocked.task.hold, Blocked)
    # The owner installs the skill and says go on; the landing goes on with its round.
    tasks.update(
        space.state,
        record.task.slug,
        lambda one: replace(one, task=replace(one.task, status="landing", hold=None)),
        blocked.revision,
    )
    later = NOW + timedelta(minutes=5)
    failed = explainer_page.Ended(tip=TIP, why="the picture did not load")
    explainer_end.ended(seen_of(space, now=later), failed, 1)
    assert tasks.read(space.state, record.task.slug).task.hold is None
    explainer_end.ended(seen_of(space, now=later), failed, 1)
    hold = tasks.read(space.state, record.task.slug).task.hold
    assert isinstance(hold, Blocked)
    assert "the picture did not load" in hold.why


# ---- the picture on the pull request ----


def context_of(
    space: places.Workspace, record: Record, forge: LocalForge
) -> frame.Context:
    """The context of the proposal of the task of `record`."""
    git = ModelGit.init(space.checkout.parent / "git", {"README.md": b"readme\n"})
    return frame.Context(
        ports=fake_ports(git, forge), workspace=space, record=record, world=world()
    )


def opened(forge: LocalForge) -> int:
    """A pull request open on the task's branch."""
    forge.pulls[1] = Pull(
        number=1,
        url=forge.url(1),
        title="Fix",
        state="open",
        head=TIP,
        head_ref=BRANCH,
        base="main",
    )
    return 1


def test_a_proposal_with_no_page_or_no_picture_is_refused_and_names_lem_doctor(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    context = context_of(
        space, record, LocalForge(remote=ModelGit(checkout=tmp_path / "remote"))
    )
    with pytest.raises(Refusal) as caught:
        propose_picture.picture_ready(context)
    assert caught.value.code == propose_picture.CODE
    assert "lem doctor" in caught.value.fix
    made_in(space)
    explainer_picture.picture_path(context.folder, TIP).write_bytes(b"not a png")
    with pytest.raises(Refusal) as again:
        propose_picture.picture_ready(context)
    assert "no picture that reads" in again.value.why


def test_a_page_deleted_after_its_record_owes_the_builder_and_refuses_the_proposal(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    context = context_of(
        space, record, LocalForge(remote=ModelGit(checkout=tmp_path / "remote"))
    )
    made_in(space)
    explainer_files.page_path(context.folder, TIP).unlink()
    with pytest.raises(Refusal) as caught:
        propose_picture.picture_ready(context)
    assert f"the explainer page of {TIP} is not there" in caught.value.why
    found = explainer_world.gathered(
        space.state, "fix-the-login", world(explained=None)
    )
    assert found.explained is None
    assert phases.due(record, found).step == "explainer"


def test_criterion_4_one_comment_holds_the_picture_and_a_newer_proposal_replaces_it(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    forge = LocalForge(remote=ModelGit(checkout=tmp_path / "remote"))
    context = context_of(space, record, forge)
    number = opened(forge)
    forge.notes[number] = [Comment(id=90, body="A teammate's word.", author="octo-cat")]
    made_in(space)
    picture = propose_picture.picture_ready(context)
    assert (
        picture.page == f".lem/state/tasks/fix-the-login/explainer/{TIP}/explainer.html"
    )
    propose_picture.picture_posted(context, number, picture)
    ours = [one for one in forge.comments(number) if propose_picture.lems(one)]
    assert len(ours) == 1
    assert ours[0].body.startswith(f"<!-- lem-explainer {TIP} 1 -->")
    assert picture.page in ours[0].body
    assert forge.pictures[ours[0].id] == (str(picture.path), propose_picture.ALT)
    # A run cut off after the post finds the comment by its marker and posts no second one.
    propose_picture.picture_posted(context, number, picture)
    assert [one.id for one in forge.comments(number)] == [90, ours[0].id]
    # A new round proposes another commit: the old comment goes, one comment holds the new one.
    newer = replace(picture, tip=OTHER, round=2)
    propose_picture.picture_posted(context, number, newer)
    found = forge.comments(number)
    assert [one.id for one in found if not propose_picture.lems(one)] == [90]
    (kept,) = (one for one in found if propose_picture.lems(one))
    assert kept.body.startswith(f"<!-- lem-explainer {OTHER} 2 -->")
    assert ours[0].id not in forge.pictures


def test_a_comment_of_another_account_that_holds_the_marker_stays_and_stops_no_post(
    tmp_path: Path,
) -> None:
    space, record = landed(tmp_path)
    forge = LocalForge(remote=ModelGit(checkout=tmp_path / "remote"))
    context = context_of(space, record, forge)
    number = opened(forge)
    made_in(space)
    picture = propose_picture.picture_ready(context)
    # Another account copies the marker of this tip and round, and of an older proposal.
    copied = Comment(id=91, body=f"{picture.marker()}\nA copy.", author="octo-cat")
    older = Comment(
        id=92,
        body=f"<!-- lem-explainer {OTHER} 1 -->\nAn older one.",
        author="octo-cat",
    )
    forge.notes[number] = [copied, older]
    propose_picture.picture_posted(context, number, picture)
    found = forge.comments(number)
    assert [one.id for one in found][:2] == [91, 92]
    (posted,) = (one for one in found if one.author == forge.login)
    assert posted.body.startswith(picture.marker())
    assert forge.pictures[posted.id] == (str(picture.path), propose_picture.ALT)


def test_a_failed_post_fails_the_step(tmp_path: Path) -> None:
    space, record = landed(tmp_path)
    forge = LocalForge(
        remote=ModelGit(checkout=tmp_path / "remote"), fail_comments=True
    )
    context = context_of(space, record, forge)
    number = opened(forge)
    made_in(space)
    with pytest.raises(Unanswered, match="did not post"):
        propose_picture.picture_posted(
            context, number, propose_picture.picture_ready(context)
        )
    assert forge.comments(number) == ()


def test_the_end_on_record_keeps_the_keys_lem_0_4_26_reads() -> None:
    old = msgspec.json.decode(OLD_PAGE.encode())
    look = "20261208T150000000000Z"
    keys = {"tip": TIP, "made": True, "at": NOW, "round": 2, "since": look}
    written = msgspec.json.decode(msgspec.json.encode(msgspec.convert(keys, Page)))
    assert set(old) <= set(written)
    assert written.get("since") == look
    assert msgspec.json.decode(OLD_PAGE.encode(), type=Page).since is None
