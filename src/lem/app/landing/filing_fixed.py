"""The places `lem land file --fixed` and `--seen` record (`model/landing/filing_marks.py`), with
git's word on the commit of `--fixed`: a commit after the tip of the review that found the
finding, up to the branch's tip, that changes a path outside the backlog folder, so that the
commit that filed or removed the item is never the fix. After a rebase or a merge of the base
since that review, a commit of the base and the rebased copy of a commit the review read are
none (`git.commits_after`, as `runs_seen.after` reads them). The merge agent still reads the line
against that commit's diff; neither word writes a file or asks Jev.
"""

from typing import TYPE_CHECKING

from lem.app.landing.backlog import FOLDER
from lem.kernel.errors import Refusal
from lem.model.landing import filing_marks
from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from lem.app.landing import frame
    from lem.model.landing.filing_flags import Flags
    from lem.model.landing.filing_place import Shelf
    from lem.records.landing.review import Filed, Reviewed


def after_review(context: frame.Context, review: Reviewed) -> frozenset[str]:
    """The sha of each commit of the task's own after the tip of `review`, up to the branch's
    tip: no commit of origin's base, no merge, and no rebased copy of a commit the review
    read."""
    tip = context.world.tip or "HEAD"
    git, base = context.ports.git, context.world.base
    found = git.commits_after(context.worktree, review.tip, tip, base)
    return frozenset(commit.sha for commit in found)


def commit_of(context: frame.Context, review: Reviewed, given: str) -> Refusal | str:
    """The full sha of the commit `given`, or why it is no fix of a finding that `review`
    found: no commit of the task's own after the review's tip (`after_review`), or one that
    changes the backlog folder alone."""
    git, worktree = context.ports.git, context.worktree
    sha = git.tip(worktree, given)
    if sha is None or sha not in after_review(context, review):
        return Refusal(
            "fixed",
            f"--fixed names {given}, which is no commit of the branch after the tip "
            f"{review.tip} of the review that found the finding, up to the branch's tip: "
            "a commit of the base, a merge or the rebased copy of a commit that review read "
            "is none",
            "name the commit that fixed the finding's defect, made after that review",
        )
    paths = git.changed_paths(worktree, f"{sha}^", sha)
    if any(not path.startswith(f"{FOLDER}/") for path in paths):
        return sha
    return Refusal(
        "fixed",
        f"--fixed names {given}, which changes no path outside the backlog folder {FOLDER}: "
        "a commit that files or removes an item is no fix of its defect",
        "name the commit that changed the code or the text the finding is about",
    )


def place_of(context: frame.Context, found: filing_marks.Found) -> Refusal | Filed:
    """The finding's place once the word records it, or why the commit is no fix of it."""
    mark, review, finding = found
    if mark.commit is None:
        return filing_marks.marked(finding, mark)
    sha = commit_of(context, review, mark.commit)
    if isinstance(sha, Refusal):
        return sha
    return filing_marks.marked(finding, mark, sha)


def marked(context: frame.Context, shelf: Shelf, flags: Flags) -> tuple[Filed, ...]:
    """The place of each finding `--fixed` and `--seen` name, or their refusal, raised before
    any other word is taken."""
    marks = filing_marks.marks_of(flags)
    if isinstance(marks, Refusal):
        raise marks
    landing = context.record.landing or Landing()
    found = filing_marks.every_found(landing, marks, shelf.holders())
    if isinstance(found, Refusal):
        raise found
    places = tuple(place_of(context, one) for one in found)
    wrong = next((one for one in places if isinstance(one, Refusal)), None)
    if wrong is not None:
        raise wrong
    return tuple(one for one in places if not isinstance(one, Refusal))
