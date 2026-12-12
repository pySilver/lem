"""The landing's first steps: `start`, `base` with a conflict's resolution, and the polish pass
(`landing.md` A)."""

from typing import Literal

from lem.records.base import Frozen, Moment, Sha, TaskPath


class Started(Frozen, frozen=True, kw_only=True):
    """`start` of a round: the branch, the base it lands on, whether a conflict on the forge
    woke it, and why the landing started over, if it did."""

    round: int
    branch: str
    base_ref: str
    conflicting: bool = False
    start_over: str | None = None
    at: Moment


class Rebuilt(Frozen, frozen=True, kw_only=True):
    """A built file that Lem wrote with its command in a stopped rebase of `base`: its path,
    the command that ran, as that run read it from the settings, and `beside` when the path
    was no file of a stop, only one that a command that ran for another file wrote too
    (`bundle.js.map` beside `bundle.js`)."""

    path: str
    command: str
    beside: bool = False


class Based(Frozen, frozen=True, kw_only=True):
    """`base`: the tip after the rebase onto `base`, the tip before it, whether the review and
    checks carried over it and the reviewed tip that carry was judged for, what the rebase
    changed that no review has shown, and each built file Lem rebuilt in it. On the mark
    written before a rebase, `rebuilt` holds each rebuild so far, so that a stop between the
    rebase and its record still names them, and `reviewed` the tip of the review that covers
    the tip before it, with `carried` false."""

    tip: Sha
    base: Sha
    before: Sha
    carried: bool
    reviewed: Sha | None = None
    unshown_paths: tuple[str, ...] = ()
    unshown_commits: tuple[Sha, ...] = ()
    at: Moment
    rebuilt: tuple[Rebuilt, ...] = ()


class Resolution(Frozen, frozen=True, kw_only=True):
    """A builder's resolution of a conflict with the base, or Lem's rebuild of its built
    files: the files, the tips before and after, the base it was made on, and the review
    attempt that read it."""

    files: tuple[str, ...]
    before: Sha
    after: Sha
    base: Sha
    read: int | None = None


class PassRun(Frozen, frozen=True, kw_only=True):
    """The test run of the polish pass: its five inputs as one digest, and its outcome."""

    inputs: str
    outcome: Literal["passed", "red", "refused", "stopped"]
    tip: Sha


class Polished(Frozen, frozen=True, kw_only=True):
    """The polish pass of the standard track: the tips before and after, its commits, what it
    filed, and its test run, which `checks` may take."""

    before: Sha
    after: Sha | None = None
    commits: int = 0
    filed: tuple[TaskPath, ...] = ()
    run: PassRun | None = None
    report: TaskPath | None = None
    at: Moment


class BaseBroken(Frozen, frozen=True, kw_only=True):
    """A criterion's test that Lem named as broken by the base, not by the polish pass: the
    criterion's number, the test's command and its files as Lem named it, the base of the run
    that named it (`Inputs.base`), the commit it was red at again (`reference`: the pass's
    start at `lem land polish --done`, its end in the checks), the tip of that run, and when.
    The files are those the freeze of `--done` leaves to the repair builder."""

    criterion: int
    command: str
    files: tuple[str, ...] = ()
    base: Sha
    reference: Sha
    tip: Sha
    at: Moment
