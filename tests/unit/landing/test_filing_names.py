"""X047 of the merged list: a filed item is written under the worktree, at each place where its
path enters. The agent's `--same` path only picks an item the shelf holds (`filing_flags.same_of`),
the name an item takes is one plain file name in the backlog folder (`item_names.names_for`,
`filing_place.itemized`), and the write checks once that the backlog folder is inside the worktree
(`filing_commits.wrote`)."""

from pathlib import PurePosixPath
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from lem.app.landing import filing_commits
from lem.app.landing.backlog import FOLDER
from lem.kernel.errors import Refusal
from lem.model.landing.filing_flags import Flags, same_of
from lem.model.landing.filing_place import Seen, Shelf, Write, itemized
from lem.model.landing.item_names import Written, names_for
from lem.model.landing.items import Defect
from lem.records.landing.review import Finding

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context

HELD = f"{FOLDER}/held.md"
SEEN = Seen(round=1, slug="the-task", day="2026-12-11", today="2026-12-11")
# Each place an item's name is made from holds a path of its own: a separator, a step up, an
# absolute path and a backslash.
PATHS = ("a/b", "../../etc/passwd", "/etc/passwd", "C:\\Users\\x\\y.py:f")


@pytest.mark.parametrize("named", ["/etc/x.md", "../x.md", "docs/backlog/../../x.md"])
def test_same_takes_only_an_item_the_shelf_holds(named: str) -> None:
    shelf = Shelf(folder=FOLDER, paths=frozenset({HELD}))
    refused = same_of(Flags(same=(f"r1.1={named}",)), FOLDER, shelf.held())
    assert isinstance(refused, Refusal)
    assert refused.code == "same"
    assert same_of(Flags(same=(f"r1.1={HELD}",)), FOLDER, shelf.held()) == {
        "r1.1": HELD
    }


@pytest.mark.parametrize("path", PATHS)
def test_an_items_names_are_plain_file_names_in_the_backlog_folder(path: str) -> None:
    defect = Defect(where=path, title=f"read {path} twice", what="it")
    names = names_for(defect)
    first = [next(names) for _ in range(3)]
    for name in first:
        assert "/" not in name
        assert "\\" not in name
        assert PurePosixPath(name).name == name
        assert name not in {".", ".."}
    finding = Finding(
        id="r1.1",
        level="nit",
        where=path,
        title=defect.title,
        what="it",
        against="over",
    )
    _, write = itemized(finding, Shelf(folder=FOLDER), SEEN, None)
    assert write is not None
    assert write.path == f"{FOLDER}/{first[0]}"
    assert PurePosixPath(write.path).parent == PurePosixPath(FOLDER)


def test_a_backlog_folder_that_leads_out_of_the_worktree_gets_no_item(
    tmp_path: Path,
) -> None:
    pending = Write(
        path=f"{FOLDER}/an-item.md",
        defect=Defect(where="a.py", title="an item", what="it"),
        written=Written(worth="later", added="2026-12-11", seen="seen"),
        round=1,
    )
    outside, linked, plain = (
        tmp_path / "outside",
        tmp_path / "linked",
        tmp_path / "plain",
    )
    outside.mkdir()
    (linked / "docs").mkdir(parents=True)
    (linked / FOLDER).symlink_to(outside, target_is_directory=True)
    with pytest.raises(Refusal) as refused:
        filing_commits.wrote(
            cast("Context", SimpleNamespace(worktree=linked)), (pending,)
        )
    assert refused.value.code == "backlog-path"
    assert list(outside.iterdir()) == []
    plain.mkdir()
    written = filing_commits.wrote(
        cast("Context", SimpleNamespace(worktree=plain)), (pending,)
    )
    assert written == (pending.path,)
    assert (plain / pending.path).read_text() == pending.text
