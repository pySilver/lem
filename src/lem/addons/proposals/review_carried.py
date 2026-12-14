"""The told files one message of the review thread carries, and the retro's count inside it (the
plan of 2026-12-13, `docs/plans/2026-12-13-repository-review-one-message.md`, task 4; the plan of
the whole, `docs/plans/2026-12-13-periodic-review-one-message.md`, decisions 5, 8 and 13).

A message carries the run's told files, those of the tell's plan (`told_plan.plan_of`): each that
waits for its receipt and each new one, which `told_plan.written` writes only when the message
goes. A review also carries, for each finding it asks, the told file that names it
(`told_files.numbers_in` over the record's sends, `told_sends.sends_of`): one an earlier message
carried too, whose receipt keeps naming that message (question 6 of the plan talk), or a new one of
the plan. A finding whose record a verdict still holds back has no told file yet, and its question
links none.

The count of builder decisions inside the message is each line of a run that the run's told files
carry (`told_files.counted_in`), never one of a file an earlier message told already. The Inbox
takes any number of attachments of any size (`plannotator inbox --help`, `attachments`: "Any
regular file, of any size", with no limit on their number), so a first tell after the update that
carries the files of several past runs carries them all in its one message.
"""

import itertools
from pathlib import Path
from typing import TYPE_CHECKING

from lem.addons.proposals import names, told_files, told_sends
from lem.records.base import Frozen

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Iterable, Iterator

    from lem.addons.proposals.told_plan import Plan

type Counted = tuple[tuple[dt.datetime, str], ...]


# The words before the retro's lines of builder decisions in a message.
COUNTED = (
    "The retro's count of the decisions that the agents of the build took and the plan did "
    "not, from their reports:"
)


def link_of(path: Path | str) -> str:
    """A Markdown link to the file `path` by its name, its path in angle brackets when it holds
    a space."""
    shown = str(path)
    target = f"<{shown}>" if " " in shown else shown
    name = shown.rpartition("/")[2]
    return f"[{name}]({target})"


def run_line(at: dt.datetime, line: str) -> str:
    """The line of builder decisions `line` of the run at `at`, under its moment."""
    moment = at.isoformat()
    return f"The run at {moment}: {line}"


class Carried(Frozen, frozen=True, kw_only=True):
    """What one message carries: every told file it attaches, oldest send first, each once; the
    told file of each finding it asks, by the finding's name; and the lines of builder decisions
    of the run's told files, each with its run's moment."""

    told: tuple[Path, ...]
    named: dict[str, Path]
    counted: Counted

    @property
    def attached(self) -> tuple[str, ...]:
        """Each told file it attaches, by its path."""
        return tuple(map(str, self.told))

    @property
    def records(self) -> str:
        """The sentence that links each told file it attaches, empty when it carries none."""
        if not self.told:
            return ""
        links = ", ".join(map(link_of, self.told))
        return f"The record of each run, for agents: {links}."

    @property
    def count(self) -> str:
        """The retro's lines of builder decisions, each under its run's moment when there are
        several; empty when it carries none."""
        if not self.counted:
            return ""
        if len(self.counted) == 1:
            only = self.counted[0][1]
            return f"{COUNTED}\n\n{only}"
        lines = "\n\n".join(itertools.starmap(run_line, self.counted))
        return f"{COUNTED}\n\n{lines}"

    @property
    def numbers(self) -> str:
        """The numbers of the newest line of builder decisions, for a subject."""
        if not self.counted:
            return "no count"
        newest = self.counted[-1][1].removeprefix(told_files.WORDS)
        return newest.partition(" (")[0].strip()


def made_texts(plan: Plan) -> Iterator[tuple[Path, str]]:
    """Each new told file of `plan`, not written yet, with its text."""
    for made in plan.made:
        yield made.path, made.text


def run_texts(plan: Plan) -> Iterator[tuple[Path, str]]:
    """Each told file of the run that `plan` gives, with its text: those that wait for their
    receipt, read from disk, then the new ones."""
    for _, path in plan.waiting:
        yield path, path.read_text(encoding="utf-8")
    yield from made_texts(plan)


def sent_texts(state: Path, named: names.Named) -> Iterator[tuple[Path, str]]:
    """Each told file already there of the record of the proposal `named`, with its text."""
    for _, path in told_sends.sends_of(state)[named.kind, named.day]:
        yield path, path.read_text(encoding="utf-8")


def named_in(
    texts: Iterable[tuple[Path, str]], name: str
) -> Iterator[tuple[Path, str]]:
    """Each told file of `texts` that names the proposal `name`."""
    for path, text in texts:
        if name in told_files.names_in(text):
            yield path, text


def told_of(state: Path, plan: Plan, name: str) -> Path | None:
    """The told file that names the finding `name`: one already there of its record, else a
    new one of `plan`; None when no told file names it yet."""
    named = names.parsed(name)
    if named is None:
        return None
    texts = itertools.chain(sent_texts(state, named), made_texts(plan))
    found = next(named_in(texts, name), None)
    return None if found is None else found[0]


def named_of(
    state: Path,
    plan: Plan,
    asked: tuple[str, ...],
) -> dict[str, Path]:
    """The told file of each finding of `asked` that one names, by the finding's name."""
    named: dict[str, Path] = {}
    for name in asked:
        path = told_of(state, plan, name)
        if path is not None:
            named[name] = path
    return named


def counted_from(texts: tuple[tuple[Path, str], ...]) -> Counted:
    """The lines of builder decisions the told files `texts` carry, with their runs' moments."""
    return tuple(line for _, text in texts for line in told_files.counted_in(text))


def carried_of(state: Path, plan: Plan, asked: tuple[str, ...] = ()) -> Carried:
    """What the message of a tell carries, its run's told files given by `plan` and the told
    file of each finding of `asked`."""
    texts = tuple(run_texts(plan))
    named = named_of(state, plan, asked)
    paths = (path for path, _ in texts)
    told = ordered((*named.values(), *paths))
    return Carried(told=told, named=named, counted=counted_from(texts))


def order_of(path: Path) -> tuple[str, str, int]:
    """Where the told file `path` stands among those of a message: its record's day, then its
    kind, then its send's number."""
    stem = told_files.stem_of(path)
    if stem is None:
        return path.name, "", 0
    return stem.day.isoformat(), stem.kind, stem.send


def ordered(paths: Iterable[Path]) -> tuple[Path, ...]:
    """`paths` each once, the older record's day first, then its kind and its send."""
    return tuple(sorted(set(paths), key=order_of))
