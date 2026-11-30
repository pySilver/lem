"""The polish pass carried through `base`'s rebase (`land.through_rebase` on `main`): the commit
it is known by, its last commit when it is done and the tip it started at while it runs, takes
the name of the commit as far from the new tip, along first parents, as it was from the tip
before, while the rebase kept each commit of the change; when git dropped one, or the start is
off the first-parent line, the pass runs again.

A pass that is not done follows only a rebase this run of `base` knows it made: its own, or the
one past a conflict that the record's `resolution` names. The tip before a rebase that a stop cut
before its record is only inferred (`base_after.recovered`), so such a pass stays as it is and
`lem land polish --done` refuses it as `rewritten`, with the way back."""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.records.landing.record import Landing

if TYPE_CHECKING:
    from collections.abc import Iterable

    from lem.app.landing import frame
    from lem.ports.git_facts import Commit
    from lem.records.base import Sha
    from lem.records.landing.start import Polished


def entry(context: frame.Context) -> Sha | None:
    """The tip the change was at before its rebase: the tip before a conflict a builder
    resolved since, else the tip `base` read."""
    found = (context.record.landing or Landing()).resolution
    if found is not None and found.after == found.before:
        return found.before
    return context.world.tip


def kept_each(context: frame.Context, start: Sha, tip: Sha) -> bool:
    """Whether the rebase from `start` to `tip` kept each commit of the change."""
    git, where, base_now = context.ports.git, context.worktree, context.world.base
    fork = git.merge_base(where, start, tip) or base_now
    return len(git.commits(where, fork, start)) == len(
        git.commits(where, base_now, tip)
    )


def polish(context: frame.Context, tip: Sha, before: Sha | None) -> Polished | None:
    """The polish pass by its names on the tip a rebase made: its last commit when it is
    done, else its start, renamed to the commit as far from the tip as it was from the tip
    before. A rebase that drops a commit drops the pass. `before` is the tip before a rebase
    a stop cut before its record, which a pass that is not done does not follow."""
    polished = (context.record.landing or Landing()).polished
    if polished is None or (polished.after is None and before is not None):
        return polished
    start = before or entry(context)
    if start is None or start == tip:
        return polished
    return carried(context, polished, start, tip)


def carried(
    context: frame.Context, polished: Polished, start: Sha, tip: Sha
) -> Polished | None:
    """The pass after the rebase from `start` to `tip`: as it was when its commit is not in
    `start`, None when the rebase dropped a commit or the walk misses it, else renamed."""
    known = polished.after or polished.before
    if not context.ports.git.is_ancestor(context.worktree, known, start):
        return polished
    if not kept_each(context, start, tip):
        return None
    name = renamed(context, known, start, tip)
    if name is None:
        return None
    if polished.after is None:
        return replace(polished, before=name)
    return replace(polished, after=name)


def renamed(context: frame.Context, known: Sha, start: Sha, tip: Sha) -> Sha | None:
    """The commit of `tip` as far from it, along first parents, as `known`, the commit the
    pass is known by, is from `start`; None when that walk from `start` does not meet `known`."""
    git = context.ports.git
    count = first_parents(git.commits(context.worktree, known, start), known, start)
    if count is None:
        return None
    return git.tip(context.worktree, f"{tip}~{count}")


def first_parents(commits: Iterable[Commit], known: Sha, start: Sha) -> int | None:
    """How many first parents lead from `start` to `known` among `commits`, git's commits of
    `start` that `known` lacks; None when the walk leaves them first: `known` is on a second
    parent of a merge, as `tip~N` never reaches it."""
    parents = {one.sha: one.parents for one in commits}
    count, here = 0, start
    while here != known:
        line = parents.get(here)
        if not line:
            return None
        here, count = line[0], count + 1
    return count
