"""The polish pass through `base`'s rebase: its start follows a rebase that kept each commit,
and a rebase that drops a patch drops the pass, done or not."""

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from msgspec.structs import replace

from lem.app.landing import base_polish, polish, polish_done
from lem.model.landing import base_kept
from lem.ports.git_facts import Commit
from lem.records.landing.start import Polished
from unit.landing.proposals import full, with_landing
from unit.landing.worlds import BASE, BASED, MOMENT, TIP, world

if TYPE_CHECKING:
    from pathlib import Path

    from lem.app.landing.frame import Context

START = "a" * 40
NEW_BASE = "b" * 39 + "c"
REBASED = "c" * 40


def test_a_dropped_patch_makes_polish_start_at_the_rebased_tip(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    record = with_landing(
        full(), polished=Polished(before=START, after=TIP, at=MOMENT, commits=1)
    )
    git = SimpleNamespace(
        merge_base=lambda *_: BASE,
        commits=lambda _, older, tip: (
            (START, TIP) if (older, tip) == (BASE, TIP) else (REBASED,)
        ),
        is_ancestor=lambda _, older, tip: older == tip or (older, tip) == (START, TIP),
    )
    context = SimpleNamespace(
        record=record,
        world=world(base=NEW_BASE),
        worktree=tmp_path,
        ports=SimpleNamespace(git=git),
    )
    landing = cast("Context", context)
    remapped = base_polish.polish(landing, REBASED, TIP)
    based = replace(BASED, tip=REBASED, base=NEW_BASE)
    context.record = base_kept.kept(record, based, remapped)
    context.world = world(base=NEW_BASE, tip=REBASED)
    context.write = lambda record, change: setattr(context, "record", change(record))
    monkeypatch.setattr(polish.polish_brief, "brief_of", lambda _, kept: kept)
    monkeypatch.setattr(polish.checks_take, "taken", lambda found: found.record)
    monkeypatch.setattr(polish_done, "touched", lambda *_: ())

    polish.started(landing)
    assert polish_done.before_of(landing) == REBASED


# The cases of `docs/plans/2026-11-29-polish-pass-survives-a-moved-base.md`: a graph of real
# shape, each commit by its first parent first, and a git that reads it as git does.

type Parents = dict[str, tuple[str, ...]]

OLD = "0" * 40
NEW = "1" * 39 + "0"


class Graph:
    """A git over one graph of commits: each commit's parents, first parent first."""

    def __init__(self, parents: Parents) -> None:
        self.parents = parents

    def ancestry(self, sha: str) -> set[str]:
        """The commit and each commit it holds."""
        seen, todo = set(), [sha]
        while todo:
            one = todo.pop()
            if one not in seen:
                seen.add(one)
                todo.extend(self.parents[one])
        return seen

    def is_ancestor(self, _: Path, older: str, tip: str) -> bool:
        return older in self.ancestry(tip)

    def merge_base(self, _: Path, one: str, other: str) -> str | None:
        shared = self.ancestry(one) & self.ancestry(other)
        best = [
            sha for sha in shared if len(self.ancestry(sha) & shared) == len(shared)
        ]
        return best[0] if best else None

    def commits(self, _: Path, since: str, until: str) -> tuple[Commit, ...]:
        fresh = self.ancestry(until) - self.ancestry(since)
        return tuple(
            Commit(sha=sha, parents=self.parents[sha], subject=sha[:2])
            for sha in sorted(fresh)
        )

    def tip(self, _: Path, rev: str) -> str | None:
        here, _tilde, steps = rev.partition("~")
        for _step in range(int(steps or 0)):
            line = self.parents[here]
            if not line:
                return None
            here = line[0]
        return here


def sha(name: str) -> str:
    """A commit's id, its name repeated."""
    return (name * 40)[:40]


def context_of(
    tmp_path: Path, graph: Graph, polished: Polished, before_tip: str
) -> Context:
    """`base`'s context after it read `before_tip` on the old base and origin's base moved."""
    record = with_landing(full(), polished=polished, resolution=None)
    made = SimpleNamespace(
        record=record,
        world=world(base=NEW, tip=before_tip),
        worktree=tmp_path,
        ports=SimpleNamespace(git=graph),
    )
    return cast("Context", made)


# The task's commit T, the pass's start A and the builder's commit P, on OLD and on NEW.
LINE: Parents = {
    OLD: (),
    NEW: (OLD,),
    sha("t"): (OLD,),
    sha("a"): (sha("t"),),
    sha("p"): (sha("a"),),
    sha("T"): (NEW,),
    sha("A"): (sha("T"),),
    sha("P"): (sha("A"),),
}
# The same, with main already holding T's change: git leaves T out of the rebase.
DROPPED: Parents = {
    **{key: LINE[key] for key in (OLD, NEW, sha("t"), sha("a"), sha("p"))},
    sha("A"): (NEW,),
    sha("P"): (sha("A"),),
}
STARTED = Polished(before=sha("a"), at=MOMENT)


def test_a_pass_that_is_not_done_starts_on_its_start_after_base_rebased_it(
    tmp_path: Path,
) -> None:
    context = context_of(tmp_path, Graph(LINE), STARTED, sha("p"))
    assert base_polish.polish(context, sha("P"), None) == replace(
        STARTED, before=sha("A")
    )


def test_a_rebase_that_leaves_out_a_commit_drops_a_pass_that_is_not_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    context = context_of(tmp_path, Graph(DROPPED), STARTED, sha("p"))
    carried = base_polish.polish(context, sha("P"), None)
    assert carried is None
    made = cast("SimpleNamespace", context)
    made.record = base_kept.kept(
        made.record, replace(BASED, tip=sha("P"), base=NEW), carried
    )
    made.world = world(base=NEW, tip=sha("P"))
    made.write = lambda record, change: setattr(made, "record", change(record))
    monkeypatch.setattr(polish.polish_brief, "brief_of", lambda _, kept: kept)
    monkeypatch.setattr(polish.checks_take, "taken", lambda found: found.record)
    restarted = polish.started(context)
    assert restarted.before == sha("P")


@pytest.mark.parametrize("graph", [LINE, DROPPED], ids=["same-counts", "other-counts"])
def test_a_tip_before_that_only_the_mark_names_leaves_a_pass_that_is_not_done_as_it_is(
    tmp_path: Path, graph: Parents
) -> None:
    context = context_of(tmp_path, Graph(graph), STARTED, sha("P"))
    assert base_polish.polish(context, sha("P"), sha("p")) == STARTED


# A merge commit made in the branch after the start, which git's `rebase.rebaseMerges` keeps:
# A, a side commit S on T, their merge M (A first), and the builder's P.
MERGED: Parents = {
    OLD: (),
    NEW: (OLD,),
    sha("t"): (OLD,),
    sha("a"): (sha("t"),),
    sha("s"): (sha("t"),),
    sha("m"): (sha("a"), sha("s")),
    sha("p"): (sha("m"),),
    sha("T"): (NEW,),
    sha("A"): (sha("T"),),
    sha("S"): (sha("T"),),
    sha("M"): (sha("A"), sha("S")),
    sha("P"): (sha("M"),),
}


@pytest.mark.parametrize("done", [False, True], ids=["running", "done"])
def test_the_start_is_counted_along_first_parents_across_a_merge(
    tmp_path: Path, *, done: bool
) -> None:
    polished = replace(STARTED, after=sha("a")) if done else STARTED
    context = context_of(tmp_path, Graph(MERGED), polished, sha("p"))
    carried = base_polish.polish(context, sha("P"), None)
    assert carried is not None
    assert (carried.after if done else carried.before) == sha("A")


def test_a_start_on_the_second_parent_of_a_merge_drops_the_pass(
    tmp_path: Path,
) -> None:
    # the merge M takes S first and A second: the first parents of P never meet A
    second: Parents = {
        **MERGED,
        sha("m"): (sha("s"), sha("a")),
        sha("M"): (sha("S"), sha("A")),
    }
    context = context_of(tmp_path, Graph(second), STARTED, sha("p"))
    assert base_polish.polish(context, sha("P"), None) is None
