"""The page that stands through a clean rebase, and the page of Lem 0.4.31
(`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, criteria 1 and 5).

The rule's case gives criterion 1's clean rebase (`page_facts.STANDING`) and finds the page of
the tip proposed before standing. The cases after it take the rule's answer as given: the step
`explainer` copies the page that stands under the new tip and names no builder, and the picture
comment of the proposal on record is edited in place for that copy, once, and no picture goes
again (task 2 and task 3, criterion 1); a page of Lem 0.4.31 stands on its drafts, while Lem
0.4.31 reads each page record this release writes as a made page of its tip in its round
(criterion 5). Whether git's merge and diffs make the rule's answer is the merge line's journey
(`journeys/landing/test_merge_line.py`, `rechecked`).
"""

from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
from msgspec.structs import replace

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.app.landing import (
    explainer_files,
    explainer_given,
    explainer_kept,
    explainer_made,
    explainer_picture,
    explainer_round,
    frame,
    pr_page,
    propose_picture,
)
from lem.app.landing.explainer_page import Ended
from lem.model.landing import explainer, page_stands
from lem.ports.forge_facts import Pull
from lem.records.landing.explainer import Page
from lem.store import tasks
from unit.landing.page_facts import LINES, facts
from unit.landing.page_landing import (
    HTML,
    MIDDLE,
    OLD,
    folder_of,
    opened,
    png,
    seen_at,
)
from unit.landing.proposals import with_landing
from unit.landing.worlds import BRANCH, PROPOSED, PULL, TIP, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.propose_picture import Picture
    from lem.kernel.envelope import Envelope
    from lem.store import places


def test_the_page_of_the_tip_proposed_before_stands_through_a_clean_rebase() -> None:
    assert page_stands.stands(facts()) == OLD


# What gh appends to a comment when it uploads the picture, below Lem's own lines.
UPLOADED = "\n![The explainer page](https://github.com/user-attachments/assets/b1)"
# A page record as Lem 0.4.31 writes it: its `Frozen` leaves out each key at its default.
WRITTEN_BEFORE = {"tip": OLD, "made": True, "at": "2026-11-25T10:00:00Z", "round": 2}
# The keys of a page that Lem 0.4.31 needs, and the round its row reads.
KEYS_BEFORE = frozenset(("tip", "made", "at", "round"))


class PageBefore(msgspec.Struct, frozen=True, kw_only=True):
    """A page record as Lem 0.4.31 reads it (`records/landing/explainer.py` of the tag v0.4.31,
    copied as it was); it reads past a key it does not know."""

    tip: str
    made: bool
    why: str | None = None
    at: datetime
    round: int | None = None
    since: str | None = None


def builders_page(folder: Path, tip: str, landing_round: int) -> Page:
    """The page and the picture a builder made for `tip` in `landing_round`, and its record."""
    page = explainer_files.page_path(folder, tip)
    page.parent.mkdir(parents=True, exist_ok=True)
    page.write_text(HTML.format(tip), encoding="utf-8")
    explainer_picture.picture_path(folder, tip).write_bytes(png())
    made = Page(tip=tip, made=True, at=MOMENT, round=landing_round)
    explainer_files.written(folder, made)
    return made


def stood(space: places.Workspace, old: Page, tip: str, landing_round: int) -> Envelope:
    """The step `explainer` for `tip` in `landing_round`, where the rule says that the page
    `old` stands."""
    record = with_landing(tasks.read(space.state, "fix-the-login"), round=landing_round)
    seen = seen_at(space, record, tip)
    return explainer_round.owed_envelope(seen, explainer_round.green_now, lambda _: old)


def stood_twice(space: places.Workspace) -> Envelope:
    """A builder's page of `OLD` in round 1, copied by the step under `MIDDLE` in round 2 and
    under `TIP` in round 3, after two clean rebases; what the second step said."""
    folder = folder_of(space)
    stood(space, builders_page(folder, OLD, 1), MIDDLE, 2)
    middle = explainer_files.page_of(folder, MIDDLE, MOMENT)
    assert middle is not None
    return stood(space, middle, TIP, 3)


def test_criterion_1_the_step_copies_the_page_that_stands_under_the_new_tip_with_no_builder(
    tmp_path: Path,
) -> None:
    space = opened(tmp_path)
    folder = folder_of(space)
    told = stood_twice(space)
    assert told.following is not None
    assert (told.following.act, told.following.command) == (
        "run",
        "lem land next fix-the-login",
    )
    assert told.outcome is not None
    assert msgspec.json.decode(told.outcome)["stood"] == MIDDLE
    assert explainer_files.page_of(folder, TIP, MOMENT) == Page(
        tip=TIP,
        made=True,
        at=MOMENT,
        round=3,
        copied_from=MIDDLE,
        copied_round=2,
        first_tip=OLD,
    )
    for path in (explainer_files.page_path, explainer_picture.picture_path):
        assert path(folder, TIP).read_bytes() == path(folder, OLD).read_bytes()
    # each reader that finds a page by its tip finds this one made in the landing's round
    assert explainer_picture.unready(folder, TIP, 3, MOMENT) is None
    kept = explainer_kept.lines_path(folder, TIP).read_text(encoding="utf-8")
    head, _, lines = kept.partition("\n")
    assert head == page_stands.first_line(TIP, 3)
    assert lines == explainer_given.path_of(folder, TIP).read_text(encoding="utf-8")


def picture_of(space: places.Workspace, tip: str, landing_round: int) -> Picture:
    """The picture `propose` takes for a builder's page of `tip` in `landing_round`."""
    return propose_picture.Picture(
        path=explainer_picture.picture_path(folder_of(space), tip),
        tip=tip,
        round=landing_round,
        page=f"explainer/{tip}/explainer.html",
    )


def test_criterion_1_the_picture_comment_of_a_page_that_stands_is_edited_in_place(
    tmp_path: Path,
) -> None:
    space = opened(tmp_path)
    stood_twice(space)
    forge = LocalForge(
        remote=ModelGit.init(tmp_path / "git", {"README.md": b"The login.\n"})
    )
    forge.pulls[PULL.number] = Pull(
        number=PULL.number,
        url=PULL.url,
        title=PULL.title,
        state="open",
        author=forge.login,
        head=TIP,
        head_ref=BRANCH,
        base="main",
        mergeable="mergeable",
    )
    # the picture of A's proposal, left by a cut run, and the one of B's, the proposal on record
    for tip, landing_round in ((OLD, 1), (MIDDLE, 2)):
        picture = picture_of(space, tip, landing_round)
        body = propose_picture.body_of(picture) + UPLOADED
        forge.comment(PULL.number, body, picture.path, propose_picture.ALT)
    old, held = forge.notes[PULL.number]
    uploaded = forge.pictures[held.id]
    record = with_landing(
        tasks.read(space.state, "fix-the-login"),
        round=3,
        proposed=replace(PROPOSED, tip=MIDDLE),
        pull=PULL,
    )
    context = frame.Context(
        ports=fake_ports(ModelGit.init(tmp_path / "repo", {}), forge),
        workspace=space,
        record=record,
        world=world(tip=TIP),
    )
    picture = propose_picture.picture_ready(context)
    # a second run, cut off after the edit and before the proposal's record, changes nothing
    for _ in range(2):
        propose_picture.picture_posted(context, PULL.number, picture)
        assert forge.comment_edits == [held.id]
        (edited,) = forge.notes[PULL.number]
        assert (edited.id, forge.pictures[edited.id]) == (held.id, uploaded)
        assert forge.comment_ids == 2
        own, _, rest = edited.body.partition("\n")
        assert own == propose_picture.MARK.format(tip=TIP, round=3)
        said = rest.splitlines()[0]
        assert OLD in said and TIP in said
        assert edited.body.endswith(UPLOADED)
    assert old.id not in forge.pictures


def test_criterion_5_a_page_of_lem_0_4_31_stands_and_lem_0_4_31_reads_each_page_written_now(
    tmp_path: Path,
) -> None:
    space = opened(tmp_path)
    folder = folder_of(space)
    path = folder / explainer_files.named(OLD, explainer.RECORD)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(msgspec.json.encode(WRITTEN_BEFORE))
    before = explainer_files.page_of(folder, OLD, MOMENT)
    assert before is not None
    assert (before.made, before.first(), pr_page.line_of(before)) == (True, OLD, None)
    # it kept no lines and no notes: its drafts written before it stand in for its lines
    drafts = {"drafted": LINES, "drafted_at": before.at - timedelta(minutes=1)}
    found = facts(page=before, kept=None, notes_kept=None, notes="# Notes\n", **drafts)
    assert page_stands.stands(found) == OLD
    # the copy under the new tip, and a builder's page with its cause, read in Lem 0.4.31 as
    # made pages of their tip in their round
    stood_twice(space)
    copy = (folder / explainer_files.named(TIP, explainer.RECORD)).read_bytes()
    fresh = page_stands.Fresh(cause="lines", part=explainer_given.CHECKS)
    drafts_of = explainer_made.drafts_of(folder, TIP)
    builders = Ended(tip=TIP, drafts=drafts_of).record(MOMENT, 3, None, fresh)
    for written in (copy, msgspec.json.encode(builders)):
        assert msgspec.json.decode(written).keys() >= KEYS_BEFORE
        read = msgspec.json.decode(written, type=PageBefore)
        assert (read.tip, read.made, read.round) == (TIP, True, 3)
