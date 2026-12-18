"""The docstring gate of Lem's own suite, on facts of its own: `tests/docstrings.py` fails a
docstring over its cap that the branch adds or makes longer, and lets through one that the fork
held: kept, moved, or renamed. Each fork docstring lets through one docstring, its closest match.
"""

import pytest

import docstrings


def _lines(count: int) -> str:
    return "\n".join(f"line {number}" for number in range(1, count + 1))


def _module(doc: str, body: str = "") -> str:
    return f'"""{doc}"""\n\n{body}'


def _function(name: str, doc: str) -> str:
    return f'def {name}():\n    """{doc}"""\n\n\n'


NINE = _lines(9)
FIVE = _lines(5)
LONG_MODULE = _module(_lines(55), _function("kept", NINE))


@pytest.mark.parametrize(
    ("fork", "tip", "failed"),
    [
        pytest.param(
            {"src/put.py": LONG_MODULE},
            {"src/put.py": LONG_MODULE + _function("h", NINE) + _function("g", FIVE)},
            ["src/put.py:h: 9 lines, cap 5"],
            id="new-nine-beside-a-kept-fifty-five",
        ),
        pytest.param(
            {},
            {"src/new.py": _module(_lines(16))},
            ["src/new.py:<module>: 16 lines, cap 15"],
            id="new-module",
        ),
        pytest.param(
            {"src/old/review_sent.py": LONG_MODULE},
            {"src/new/review_sent.py": LONG_MODULE},
            [],
            id="moved-file",
        ),
        pytest.param(
            {"a.py": _function("f", NINE)},
            {"a.py": _function("g", NINE)},
            [],
            id="renamed-function",
        ),
        pytest.param(
            {"a.py": _function("f", NINE)},
            {"a.py": _function("f", NINE) + _function("g", NINE)},
            ["a.py:g: 9 lines, cap 5"],
            id="copied-function",
        ),
        pytest.param(
            {"a.py": _function("f", NINE)},
            {"a.py": _function("g", NINE) + _function("f", NINE)},
            ["a.py:g: 9 lines, cap 5"],
            id="copied-above-its-original",
        ),
        pytest.param(
            {"a.py": _function("f", NINE)},
            {"a.py": _function("f", _lines(10))},
            ["a.py:f: 10 lines, cap 5"],
            id="made-longer",
        ),
        pytest.param(
            {"a.py": _function("run", NINE)},
            {"a.py": _function("run_old", NINE) + _function("run", _lines(8))},
            ["a.py:run: 8 lines, cap 5"],
            id="renamed-beside-a-new-one-of-its-name",
        ),
        pytest.param(
            {"a.py": _module(NINE)},
            {"a.py": _module(NINE, _function("f", NINE))},
            ["a.py:f: 9 lines, cap 5"],
            id="a-module-text-in-a-function",
        ),
    ],
)
def test_a_docstring_over_its_cap_fails_unless_the_fork_held_it(
    fork: dict[str, str], tip: dict[str, str], failed: list[str]
) -> None:
    assert docstrings.findings(fork, tip) == failed
