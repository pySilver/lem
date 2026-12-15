"""The move of an item the owner's Keep wrote on release 0.4.34 (decision 7 of
`docs/plans/2026-12-14-backlog-counts-only-its-folder.md`). That Keep wrote the item in the
reviewer's folder alone, at the path the finding's pass names, and the finding names that path:
the board's look moves it into the backlog folder once, where the page shows it under Later, and
leaves each old proposal file of that folder where it is.

The pass is this release's, as a verdict of a build of `main` records it, then kept on 0.4.34 after
a return to it: the item is made by this release's Keep, which writes the same bytes, then put
where 0.4.34's Keep puts it, with the path of the pass in the finding. A pass that 0.4.34 recorded
names the same path, so the case holds for it too.
"""

from pathlib import Path

import msgspec

from fixtures.board.moments import NOW
from lem.addons.inbox import kept_moves
from lem.addons.proposals import (
    heads,
    judging,
    note_writes,
    review_findings,
    review_keep,
)
from lem.board.views.backlog import groups
from lem.board.views.backlog.read import read
from lem.board.views.world import Place
from lem.store import places, reviewer_items
from unit.addons.flow.test_repository_review import MON, TUE, Lem
from unit.addons.flow.test_review_keep import (
    FOLDER,
    TWO_MESSAGES,
    backlog,
    passed_path,
    reviewed_on_monday,
)


def kept_on_the_release_before(lem: Lem) -> tuple[str, Path]:
    """Monday's review, whose first finding the owner kept on release 0.4.34, as its Keep leaves
    it: the item in the reviewer's folder alone, at the name of the path its pass names, and his
    finding naming that path; the finding's name, and the item's file there."""
    keys = reviewed_on_monday(lem, "retro", (TWO_MESSAGES, "Wait for the port"))
    kept, _ = (one.name for one in review_findings.open_of(lem.state))
    with reviewer_items.held(lem.state):
        why = review_keep.kept(
            lem.state, kept, review_keep.Answer(pick=keys[0], review=MON), TUE
        )
    assert why is None
    named = passed_path(lem, kept)
    (lem.checkout / FOLDER / Path(named).name).unlink()
    found = review_findings.read(lem.state)
    every = tuple(
        msgspec.structs.replace(one, item_path=named) if one.name == kept else one
        for one in found.findings
    )
    review_findings.write(lem.state, msgspec.structs.replace(found, findings=every))
    return kept, reviewer_items.file_of(lem.state, named)


def later(lem: Lem) -> list[str]:
    """The path of each item the board's backlog page shows under Later."""
    place = Place(repo="shop", base="main", path=str(lem.checkout))
    shelved = read(lem.checkout, place, NOW)
    return [entry.path for entry in groups.worth_entries(shelved, "later")]


def test_an_item_kept_on_the_release_before_moves_into_the_backlog_once(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    kept, copy = kept_on_the_release_before(lem)
    written = copy.read_bytes()
    moved = f"{FOLDER}/{copy.name}"
    assert later(lem) == []

    problem = kept_moves.step(places.workspace(lem.checkout))

    assert problem is None
    item = lem.checkout / moved
    assert backlog(lem) == [item]
    assert item.read_bytes() == written
    # The release before still reads the kept cause there.
    assert copy.read_bytes() == written
    assert later(lem) == [moved]
    finding = review_findings.read(lem.state).of(kept)
    assert finding is not None
    assert (finding.state, finding.item_path) == ("kept", moved)
    assert judging.item_there(lem.state, finding)
    shelf = note_writes.shelf_of(lem.state, TUE, noting=True)
    assert shelf.item_of(kept) == item

    # Once: after the owner deletes the item, the next look writes nothing, and the
    # finding's item is gone, whatever the copy holds.
    item.unlink()
    again = kept_moves.step(places.workspace(lem.checkout))

    assert again is None
    assert backlog(lem) == []
    assert not judging.item_there(lem.state, finding)


def test_an_old_proposal_file_of_the_reviewers_folder_stays_where_it_is(
    tmp_path: Path,
) -> None:
    lem = Lem(tmp_path)
    _, copy = kept_on_the_release_before(lem)
    # An old proposal of the night, as the release before 0.4.34 filed one: its head names
    # its proposal, and no finding of the review keeps it.
    old = copy.parent / "proposal-night-2026-11-30-1.md"
    text = (
        "---\nworth: later\nwhere: src/app/export.py\nadded: 2026-11-30\nproposals:\n"
        "- 'night of 2026-11-30 #1'\n---\n# Retry the fetch\n"
    )
    old.write_text(text, "utf-8")
    assert heads.read(old).proposals == ("night of 2026-11-30 #1",)

    problem = kept_moves.step(places.workspace(lem.checkout))

    assert problem is None
    assert backlog(lem) == [lem.checkout / FOLDER / copy.name]
    assert old.read_text("utf-8") == text
    assert later(lem) == [f"{FOLDER}/{copy.name}"]
