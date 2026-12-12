"""The command line of `lem`: rows C202 to C204 of area 13 of the merged list
(`docs/plans/2026-12-11-suite-command-line.md`, task 1).

Each case is a call of `lem.cli.lazy.main` with the words of a call, in this process, so that a
path that skips `output.py` goes red too. A case that needs a leaf puts a stand-in in the place of
`run` of `lem land next`; a case that faults has Lem's home in `tmp_path`.
"""

import json
from dataclasses import dataclass
from typing import TYPE_CHECKING

import msgspec
import pytest

from lem.cli import lazy
from lem.cli.group import LazyGroup, loaded
from lem.cli.land import next as due
from lem.kernel import logs
from lem.kernel.envelope import Envelope, Failed, Refused
from lem.kernel.errors import Fault, Refusal

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

type Words = tuple[str, ...]
type Seen = Callable[[str, str, Path], None]

REFUSED = Refused(code="moved", why="the head moved", fix="read the head again")
FAILED = Failed(line="the record is torn", log="/tmp/lem-test/lem.log")


def called(capsys: pytest.CaptureFixture[str], *argv: str) -> tuple[int, str, str]:
    """`lem ARGV` in this process: its exit code, its standard output and its standard error."""
    code = lazy.main(list(argv))
    out, err = capsys.readouterr()
    return code, out, err


def commands(group: LazyGroup, words: Words = ()) -> list[Words]:
    """The words of `group` and of each command under it, from the tables' names: an entry whose
    module loads as a group gives its own table's entries, and one whose module does not load is
    still a command, by its words, so that a dead entry reaches a case of its own."""
    found = [words]
    for name, path in group.table:
        try:
            command = loaded(path)
        except Refusal, Fault, ImportError, AttributeError:
            found.append((*words, name))
            continue
        if isinstance(command, LazyGroup):
            found += commands(command, (*words, name))
        else:
            found.append((*words, name))
    return found


def usage_of(out: str) -> Words:
    """The command's words at the start of the usage line of a help: `lem land next`."""
    first = out.split("\n", 1)[0].split()[1:]
    named: list[str] = []
    for word in first:
        if not word[:1].islower():
            break
        named.append(word)
    return tuple(named)


@pytest.mark.parametrize(
    "words", commands(lazy.ROOT), ids=lambda words: " ".join(words) or "lem"
)
def test_each_command_of_the_tree_answers_its_help(
    capsys: pytest.CaptureFixture[str], words: Words
) -> None:
    code, out, err = called(capsys, *words, "--help")
    assert (code, err) == (0, "")
    assert usage_of(out) == ("lem", *words)


def one_envelope(out: str) -> dict[str, object]:
    """The one envelope of standard output, as JSON."""
    assert out.endswith("\n")
    assert out.count("\n") == 1
    said = json.loads(out)
    assert isinstance(said, dict)
    return said


def wrong_call(out: str, err: str, log: Path) -> None:
    """Click's own error, on standard error, and nothing on standard output."""
    assert (out, bool(err)) == ("", True)


def the_envelope(given: Envelope) -> Seen:
    """The envelope `given` as the one envelope of standard output, and nothing on standard
    error."""

    def seen(out: str, err: str, log: Path) -> None:
        assert err == ""
        assert one_envelope(out) == msgspec.to_builtins(given)

    return seen


def logged_fault(out: str, err: str, log: Path) -> None:
    """Lem's own fault as the one envelope, with no refusal and no result, its `log` the `lem.log`
    of the home in `tmp_path`, and a traceback there."""
    assert err == ""
    said = one_envelope(out)
    assert (said["ok"], set(said)) == (False, {"ok", "fault"})
    fault = said["fault"]
    assert isinstance(fault, dict)
    assert fault["log"] == str(log)
    assert log.is_file()
    assert "Traceback (most recent call last)" in log.read_text(encoding="utf-8")


def version_only(out: str, err: str, log: Path) -> None:
    """One JSON object of `root`, `version`, `commit`, `runs` and `moved`, with no envelope's
    key."""
    assert err == ""
    said = json.loads(out)
    assert isinstance(said, dict)
    assert set(said) == {"root", "version", "commit", "runs", "moved"}


def refuses(call: due.Call) -> object:
    raise Refusal(REFUSED.code, REFUSED.why, REFUSED.fix)


def breaks(call: due.Call) -> object:
    raise RuntimeError("the record is torn")


def returns(envelope: Envelope) -> Callable[[due.Call], object]:
    return lambda call: envelope


@dataclass(frozen=True)
class Case:
    argv: Words
    code: int
    seen: Seen
    # the stand-in for `run` of `lem land next`, for a case that reaches the leaf
    leaf: Callable[[due.Call], object] | None = None


NOT_OK = Envelope(ok=False)
CASES = [
    pytest.param(
        Case(("land", "next", "x", "--no-such-option"), 2, wrong_call),
        id="C203-wrong-call",
    ),
    pytest.param(
        Case(
            ("land", "next", "x"),
            1,
            the_envelope(Envelope(ok=False, refusal=REFUSED)),
            refuses,
        ),
        id="C203-raised-refusal",
    ),
    pytest.param(
        Case(("land", "next", "x"), 3, logged_fault, breaks), id="C203-raised-fault"
    ),
    pytest.param(
        Case(
            ("land", "next", "x"),
            1,
            the_envelope(Envelope(ok=False, refusal=REFUSED)),
            returns(Envelope(ok=False, refusal=REFUSED)),
        ),
        id="C203-returned-refusal",
    ),
    pytest.param(
        Case(
            ("land", "next", "x"),
            3,
            the_envelope(Envelope(ok=False, fault=FAILED)),
            returns(Envelope(ok=False, fault=FAILED)),
        ),
        id="C203-returned-fault",
    ),
    pytest.param(
        Case(("land", "next", "x"), 3, logged_fault, returns(NOT_OK)),
        id="C203-returned-not-ok",
    ),
    pytest.param(Case(("version",), 0, version_only), id="C204-version"),
]


@pytest.mark.parametrize("case", CASES)
def test_cli(
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    case: Case,
) -> None:
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    if case.leaf is not None:
        monkeypatch.setattr(due, "run", case.leaf)
    code, out, err = called(capsys, *case.argv)
    assert code == case.code
    case.seen(out, err, tmp_path / "lem" / logs.LOG)
