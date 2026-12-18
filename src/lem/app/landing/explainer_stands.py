"""The facts of the rule of a page that stands (`model/landing/page_stands.py`), gathered before
a builder starts and again before `--made` writes. The rule is asked only for another tip proposed
before whose page is made and whose picture reads; else no page stands, and git is not asked.

The facts: git's merge of the old tip onto the fetched base, against the tree now
(`propose_onto.onto`); both changes from the bases their checks ran on; the reviews, the kept
lines and notes, and the owner's last look. A look of the owner does not stop the page when the
board server's run at the front of the merge line asks: the owner gets no second question there.

`fresh` gives the cause the pull request's text keeps for a clean rebase; neither `no-page` nor
`tree` is one.
"""

from datetime import UTC, datetime
from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import (
    explainer_files,
    explainer_given,
    explainer_inputs,
    explainer_kept,
    explainer_picture,
    propose_onto,
)
from lem.app.landing import world as worlds
from lem.app.landing.frame import bound
from lem.model.landing import page_stands
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.app.landing.explainer_round import Seen
    from lem.ports.git import Git
    from lem.ports.git_facts import DiffStat
    from lem.records.base import Moment
    from lem.records.landing.explainer import Page
    from lem.records.landing.propose import Proposed
    from lem.store.places import Workspace

NO_PAGE = "no-page"
# The causes that are no clean rebase, which the page record of a builder's page does not keep.
UNKEPT = frozenset((NO_PAGE, "tree"))


def asked(
    workspace: Workspace,
    seen: Seen,
    lines: Callable[[], str],
    *,
    carries: bool = False,
) -> Page | page_stands.Fresh:
    """The page record of the tip proposed before, when its page and picture stand for the
    worktree's tip of `seen`; else why an agent makes a new page. `lines` gives the lines Lem
    gives a page builder now; `carries` says that the board server's run at the front of the
    merge line asks, whose authority carries (`page_stands.Facts.carries`)."""
    proposed = (seen.record.landing or Landing()).proposed
    page = before(seen, proposed)
    if proposed is None or page is None:
        return page_stands.Fresh(cause=NO_PAGE)
    facts = gathered(workspace, seen, proposed, page, lines())
    found = page_stands.stands(replace(facts, carries=carries))
    return page if isinstance(found, str) else found


def fresh(found: Page | page_stands.Fresh) -> page_stands.Fresh | None:
    """The cause the record of a builder's page keeps: None when the page stands, and for no
    page proposed before or a rebase that changed the tree."""
    if not isinstance(found, page_stands.Fresh) or found.cause in UNKEPT:
        return None
    return found


def before(seen: Seen, proposed: Proposed | None) -> Page | None:
    """The page record of the tip `proposed` proposed before, when it is another tip than the
    worktree's, its page is made for it and its picture reads; else None."""
    if proposed is None or proposed.tip == seen.tip:
        return None
    page = explainer_files.page_of(seen.folder, proposed.tip, seen.now)
    if page is None or not page.made:
        return None
    return page if explainer_picture.kept(seen.folder, proposed.tip) else None


def gathered(
    workspace: Workspace, seen: Seen, proposed: Proposed, page: Page, lines: str
) -> page_stands.Facts:
    """The rule's facts for the page `page` of the tip `proposed` proposed before, with the
    lines `lines` Lem gives a page builder now."""
    git = bound(workspace).git
    old, folder = proposed.tip, seen.folder
    drafted = explainer_given.path_of(folder, old)
    return page_stands.Facts(
        proposed=old,
        page=page,
        picture=True,
        onto=onto_now(workspace, seen, old),
        reviews=(seen.record.landing or Landing()).reviews,
        lines=lines,
        kept=explainer_kept.text_of(explainer_kept.lines_path(folder, old)),
        drafted=explainer_kept.text_of(drafted),
        drafted_at=written_at(drafted),
        notes_kept=explainer_kept.text_of(explainer_kept.notes_path(folder, old)),
        notes=explainer_kept.notes_now(folder),
        diff_before=diff_of(git, seen.worktree, proposed.base, old),
        diff_now=diff_of(
            git, seen.worktree, explainer_inputs.checked_base(seen.record), seen.tip
        ),
        look=seen.since.look if seen.since else None,
    )


def onto_now(workspace: Workspace, seen: Seen, old: str) -> bool:
    """Whether git merges the commit `old` onto origin's base now with no conflict, into the
    tree of the worktree's tip; False when git no longer has `old`."""
    ports = bound(workspace)
    if not holds(ports.git, seen.worktree, old):
        return False
    world = worlds.origin(ports, workspace, seen.record, seen.now)
    world = worlds.in_worktree(ports, seen.worktree, world)
    return propose_onto.onto(ports.git, seen.worktree, old, world)


def diff_of(
    git: Git, where: Path, since: str | None, until: str | None
) -> DiffStat | None:
    """Git's `diff_stat` from `since` to `until` in the worktree `where`; None when either is
    not given or not in the repository."""
    if since is None or until is None:
        return None
    if not holds(git, where, since) or not holds(git, where, until):
        return None
    return git.diff_stat(where, since, until)


def holds(git: Git, where: Path, sha: str) -> bool:
    """Whether the commit `sha` is in the repository of the worktree `where`."""
    return git.tip(where, sha) is not None


def written_at(path: Path) -> Moment | None:
    """The moment the file `path` was last written, None while none is there."""
    try:
        stamp = path.stat().st_mtime
    except FileNotFoundError:
        return None
    return datetime.fromtimestamp(stamp, tz=UTC)
