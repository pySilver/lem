"""The rule of a page that stands (`model/landing/page_stands.py`,
`docs/plans/2026-12-12-page-stands-through-a-clean-rebase.md`, task 1, criteria 1, 3 and 4): from
the facts the step `explainer` gathers, the tip whose page and picture stand for the tip now, or
the cause why an agent makes a new page.

The contract these cases call, written before the code:

- `page_stands.Facts`, a frozen msgspec record of keyword fields: `proposed`, the tip proposed before (None
  when none was); `page`, its page record, and `picture`, whether its picture reads; `onto`,
  whether git's merge of that tip onto origin's base now is clean and is the tree of the tip now;
  `reviews`, the landing's reviews; `lines`, the lines Lem gives a page builder now
  (`explainer_given.text_of`); `kept`, the text of `explainer/OLDTIP/lines.md`, its first line
  (`first_line`), a newline, then the lines the old page was made from, or None; `drafted` and
  `drafted_at`, the drafts' lines file of the old tip and its modification time, for a page of
  Lem 0.4.31, which keeps no copy (None when there is none); `notes_kept` and `notes`, the
  notes the old page was made from and `notes.md` now; `diff_before` and `diff_now`, git's
  `diff_stat` of the old tip from its base and of the tip now from the base now; `look`, the
  owner's look a page of the tip now would open with (None on a first look).
- `page_stands.first_line(tip, round)`: the first line of the kept copy, which names the tip and
  the round its page was made for.
- `page_stands.stands(facts)`: the tip whose page stands, or `page_stands.Fresh(cause, part)`:
  the key of the cause (`no-page`, `tree`, `files`, `review`, `lines`, `notes`, `look`,
  `no-lines`) and, for `lines`, the heading of the first part of the lines that differs, as
  `explainer_given` writes it; None for every other cause.

The cases after the rule's (tasks 2 and 3) take the rule's answer as given: the step `explainer`
copies the page that stands under the new tip and names no builder (criterion 1); the picture
comment of the proposal on record is edited in place for that copy, once, and no picture goes
again (criterion 1); the pull request's body says, before its results, for which tip the page was
made and that it holds for the tip now, and its checks line names that tip (criterion 2);
`--made` keeps the cause of a new page after a clean rebase, which the body says (criterion 4);
and a page of Lem 0.4.31 stands on its drafts, while Lem 0.4.31 reads each page record this
release writes as a made page of its tip in its round (criterion 5).
"""

import html
import io
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import msgspec
import pytest
from msgspec.structs import replace
from PIL import Image

from fakes.forge import LocalForge
from fakes.git import ModelGit
from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.app.landing import (
    explainer_end,
    explainer_files,
    explainer_given,
    explainer_held,
    explainer_kept,
    explainer_made,
    explainer_picture,
    explainer_round,
    frame,
    pr_page,
    pr_results,
    pr_text,
    propose_picture,
)
from lem.app.landing.explainer_page import Ended
from lem.kernel.errors import Refusal
from lem.model.landing import (
    explainer,
    page_stands,
    propose,
    propose_careful,
    propose_notes,
)
from lem.model.landing.propose_facts import Facts
from lem.model.landing.propose_runs import SHORT
from lem.ports.forge_facts import Pull
from lem.ports.git_facts import DiffStat
from lem.records.landing.checks import Outcome
from lem.records.landing.explainer import Page
from lem.records.landing.review import Reviewed
from lem.store import places, tasks
from unit.landing.proposals import FULL_NOTES, checked, full, with_landing
from unit.landing.worlds import BRANCH, PREPARED, PROPOSED, PULL, TIP, task, world
from unit.task.spaces import workspace

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.propose_picture import Picture
    from lem.kernel.envelope import Envelope
    from lem.records.record import Record

OLD = "a" * 40
ROUND = 3
PAGE = Page(tip=OLD, made=True, at=MOMENT, round=ROUND)
DIFF = DiffStat(paths=("src/lem/model/landing/login.py",), added=12, removed=3)
NOTES = (
    "# Notes\n\n## Decisions\n\n- The login keeps its form: the owner reads it daily.\n"
)
PARTS = {
    explainer_given.VERDICT: "Green.",
    explainer_given.CHECKS: "Checks: 6 commands passed",
    explainer_given.CRITERIA: "1. The login works. Test: `tests/unit/test_login.py`, it failed on the base.",
    explainer_given.DECISIONS: "- The form keeps its two fields (the lead).",
    explainer_given.HIS: explainer_given.NONE,
    explainer_given.OPEN: explainer_given.GREEN,
}
# What each part says after the change that a row names: one part differs, the rest stay.
CHANGED = {
    explainer_given.VERDICT: "Not green:\nThe review found a must-fix.",
    explainer_given.CHECKS: "Checks: 7 commands passed",
    explainer_given.CRITERIA: "1. The login works. Test: `tests/unit/test_login.py`, it passed on the base.",
    explainer_given.DECISIONS: "- The form keeps one field (the lead).",
    explainer_given.HIS: "- Merge 1111111 (the owner).",
    explainer_given.OPEN: "- The review found a must-fix.",
}


def lines_of(parts: dict[str, str]) -> str:
    """A lines file in the form of `explainer_given.text_of`, each part under its heading."""
    shown = [explainer_given.TITLE.format("fix-the-login"), ""]
    for heading, text in parts.items():
        shown.extend((heading, "", text, ""))
    return "\n".join(shown)


def review_at(at: datetime, answered: tuple[str, ...] = ("codex",)) -> Reviewed:
    """A review of the change at the moment `at`, answered by the reviewers `answered` (none for
    a silent attempt)."""
    return Reviewed(
        attempt=1,
        tip=OLD,
        of="change",
        scope="whole",
        floor="read",
        kind="read",
        answered=answered,
        at=at,
    )


LINES = lines_of(PARTS)
EARLIER = review_at(MOMENT - timedelta(hours=1))
# The facts of a clean rebase that changed nothing a page tells: criterion 1's case.
STANDING = page_stands.Facts(
    proposed=OLD,
    page=PAGE,
    picture=True,
    onto=True,
    reviews=(EARLIER,),
    lines=LINES,
    kept=f"{page_stands.first_line(OLD, ROUND)}\n{LINES}",
    drafted=None,
    drafted_at=None,
    notes_kept=NOTES,
    notes=NOTES,
    diff_before=DIFF,
    diff_now=DIFF,
    look=None,
)


def facts(**changed: object) -> page_stands.Facts:
    """The facts of criterion 1's clean rebase, with the fields `changed` names."""
    return replace(STANDING, **changed)


def test_the_page_of_the_tip_proposed_before_stands_through_a_clean_rebase() -> None:
    assert page_stands.stands(facts()) == OLD


REBASED = {
    "a conflict or another tree": ({"onto": False}, "tree"),
    "a commit of the change gone into the base": (
        {"diff_now": DiffStat(paths=DIFF.paths, added=9, removed=3)},
        "files",
    ),
}


@pytest.mark.parametrize("case", REBASED.values(), ids=REBASED.keys())
def test_a_rebase_that_changed_the_change_stands_no_page(
    case: tuple[dict[str, object], str],
) -> None:
    changed, cause = case
    assert page_stands.stands(facts(**changed)) == page_stands.Fresh(cause=cause)


def told(heading: str) -> tuple[dict[str, object], page_stands.Fresh]:
    """A row whose lines now differ from the old page's in the part under `heading` only."""
    now = lines_of(PARTS | {heading: CHANGED[heading]})
    return {"lines": now}, page_stands.Fresh(cause="lines", part=heading)


RETOLD = {
    "the verdict": told(explainer_given.VERDICT),
    "the checks line": told(explainer_given.CHECKS),
    "a criterion's proof": told(explainer_given.CRITERIA),
    "a decision taken for the owner": told(explainer_given.DECISIONS),
    "a decision the owner took": told(explainer_given.HIS),
    "what keeps it from green": told(explainer_given.OPEN),
    "a review answered after the page": (
        {"reviews": (EARLIER, review_at(MOMENT + timedelta(hours=1)))},
        page_stands.Fresh(cause="review"),
    ),
    # A builder now gets the line that no review gave a usable answer
    # (`explainer_inputs.owed`), which the old page does not tell.
    "a silent review attempt after the page": (
        {"reviews": (EARLIER, review_at(MOMENT + timedelta(hours=1), answered=()))},
        page_stands.Fresh(cause="review"),
    ),
    "the notes' decisions": (
        {"notes": NOTES.replace("keeps its form", "takes a new form")},
        page_stands.Fresh(cause="notes"),
    ),
    "a look of the owner the new page opens with": (
        {"look": "20261125T110000Z"},
        page_stands.Fresh(cause="look"),
    ),
    "a look of the owner the old page opened with": (
        {
            "page": Page(
                tip=OLD, made=True, at=MOMENT, round=ROUND, since="20261125T090000Z"
            )
        },
        page_stands.Fresh(cause="look"),
    ),
    "no copy of the old page's lines": (
        {"kept": None},
        page_stands.Fresh(cause="no-lines"),
    ),
    "a copy of another round's lines": (
        {"kept": f"{page_stands.first_line(OLD, ROUND - 1)}\n{LINES}"},
        page_stands.Fresh(cause="no-lines"),
    ),
    "drafts of Lem 0.4.31 written after its page": (
        {"kept": None, "drafted": LINES, "drafted_at": MOMENT + timedelta(minutes=1)},
        page_stands.Fresh(cause="no-lines"),
    ),
}


@pytest.mark.parametrize("case", RETOLD.values(), ids=RETOLD.keys())
def test_a_clean_rebase_gets_a_new_page_when_the_old_one_would_read_otherwise(
    case: tuple[dict[str, object], page_stands.Fresh],
) -> None:
    changed, fresh = case
    assert page_stands.stands(facts(**changed)) == fresh


# The step, the record, the pull request and the picture comment (task 2 and task 3, criteria 1,
# 2, 4 and 5): the step `explainer` with the rule's answer given (`owed_envelope`'s `stands`),
# `--made` with it (`explainer_end.ended`), the pull request's body, and the picture comment
# over `LocalForge`. Whether git's merge and diffs make the rule's answer is the merge line's
# journey (`journeys/landing/test_merge_line.py`, `rechecked`).

MIDDLE = "d" * 40
HTML = "<!DOCTYPE html>\n<html><body><main>The change{0}</main></body></html>\n"
MARKDOWN = "# The change of fix-the-login\n{0}"
# What gh appends to a comment when it uploads the picture, below Lem's own lines.
UPLOADED = "\n![The explainer page](https://github.com/user-attachments/assets/b1)"
OUTCOMES = (
    Outcome(
        command="ruff check",
        exit=0,
        last="All checks passed!",
        output="1.txt",
        passed=True,
    ),
    Outcome(command="pytest -q", exit=0, last="12 passed", output="2.txt", passed=True),
)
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


def png() -> bytes:
    """A small PNG picture, as `take-screenshot` writes one."""
    kept = io.BytesIO()
    Image.new("RGB", (8, 4), "white").save(kept, "PNG")
    return kept.getvalue()


def opened(tmp_path: Path) -> places.Workspace:
    """The workspace of a task in its landing, prepared for its proposal."""
    space = workspace(tmp_path / "shop")
    tasks.create(space.state, task("landing", **PREPARED))
    return space


def folder_of(space: places.Workspace) -> Path:
    """The task's folder."""
    return places.task_folder(space.state, "fix-the-login")


def seen_at(space: places.Workspace, record: Record, tip: str) -> explainer_round.Seen:
    """What `lem land explainer` reads for `record` with the worktree at `tip`."""
    return explainer_round.Seen(
        record=record,
        state=space.state,
        folder=folder_of(space),
        worktree=space.checkout / ".lem" / "worktrees" / "fix-the-login",
        tip=tip,
        skill=True,
        now=MOMENT,
    )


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


def drafted(folder: Path, tip: str, lines: tuple[str, ...]) -> explainer_made.Drafts:
    """The builder's three drafts of the page of `tip`, each with `lines` copied in."""
    found = explainer_made.drafts_of(folder, tip)
    assert found.picture is not None
    found.page.parent.mkdir(parents=True, exist_ok=True)
    shown = "".join(f"<p>{html.escape(line)}</p>" for line in lines)
    found.page.write_text(HTML.format(shown), encoding="utf-8")
    found.markdown.write_text(
        MARKDOWN.format("".join(f"\n{line}\n" for line in lines)), encoding="utf-8"
    )
    found.picture.write_bytes(png())
    return found


def made_after(space: places.Workspace, fresh: page_stands.Fresh) -> Page:
    """`lem land explainer --made` of a builder's page of `TIP`, where the rule asked again
    says `fresh`."""
    record = tasks.read(space.state, "fix-the-login")
    seen = seen_at(space, record, TIP)
    lines = explainer_held.held_lines(record, ())
    given = Ended(tip=TIP, drafts=drafted(seen.folder, TIP, lines))
    return explainer_end.ended(
        seen, given, 1, explainer_round.green_now, lambda _: fresh
    )


def body_of(merge_page: Page | None) -> list[str]:
    """The lines of the body of a proposal of a task on the standard track whose two check
    commands passed on `TIP`, with `merge_page` the page record of the proposed tip."""
    record = checked(full(), outcomes=OUTCOMES)
    facts = Facts(notes=FULL_NOTES, merge_page=merge_page)
    careful = propose_careful.why(record, facts)
    notes = propose_notes.parsed(facts.notes)
    assert not isinstance(notes, Refusal)
    proposal = propose.Proposal(
        push=False,
        proposed=propose.made(record, world(), careful),
        careful=careful,
        notes=notes,
    )
    return pr_text.body(record, proposal, facts).splitlines()


def test_criterion_2_near_the_top_the_pull_request_says_the_page_stands_for_the_tip() -> (
    None
):
    copy = Page(
        tip=TIP,
        made=True,
        at=MOMENT,
        round=3,
        copied_from=MIDDLE,
        copied_round=2,
        first_tip=OLD,
    )
    lines = body_of(copy)
    results = lines.index(pr_results.LEAD)
    (said,) = (line for line in lines[:results] if OLD[:SHORT] in line)
    assert TIP[:SHORT] in said
    commands = [found.command for found in OUTCOMES]
    (checks,) = (
        line
        for line in lines[results + 1 : results + 6]
        if all(command in line for command in commands)
    )
    assert TIP[:SHORT] in checks


def test_criterion_4_the_cause_of_a_new_page_after_a_clean_rebase_is_kept_and_said(
    tmp_path: Path,
) -> None:
    space = opened(tmp_path)
    cause = page_stands.Fresh(cause="lines", part=explainer_given.CHECKS)
    made = made_after(space, cause)
    assert explainer_files.page_of(folder_of(space), TIP, MOMENT) == made
    assert (made.fresh, made.fresh_part) == ("lines", explainer_given.CHECKS)
    lines = body_of(made)
    head = lines[: lines.index(pr_results.LEAD)]
    (said,) = (line for line in head if pr_page.PARTS[explainer_given.CHECKS] in line)
    assert TIP[:SHORT] in said
    # a rebase with a conflict is no clean rebase: the page keeps no cause, and the text says
    # nothing of it
    conflict = made_after(space, page_stands.Fresh(cause="tree"))
    assert (conflict.fresh, conflict.fresh_part) == (None, None)
    assert body_of(conflict) == body_of(None)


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
