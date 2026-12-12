"""The list `shared.tsv`: each module of `tests/` that the suite added or changed and that a test
of `inventory.tsv` imports.

A module of `tests/` is added or changed when its file in the copy of 887ac9dae's `tests/` is
missing from the copy of its parent's, or holds other bytes. It is the suite's to read when a
module that holds a test of `inventory.tsv` imports it, as `inventory.py` of the lens task's
folder reads an import (`imported`, with `tests/` first on `sys.path`, as pyproject.toml's
`pythonpath` puts it): a relative import, a fixture that pytest finds in a `conftest.py`, and a
file read by its path are not imports, and a module imported only through another is not listed
for that.

Each line, under a header, is tab-separated:

- `module`: the module's path from the folder that holds `tests/`;
- `change`: `added` or `changed`;
- `names`: the names that the modules of the suite's tests import from it, `*` for the whole
  module;
- `by the suite`: each module that holds a test of `inventory.tsv` and imports it;
- `by others`: each module that imports it and holds a test of `before.tsv` that 887ac9dae still
  has, or holds no test of `inventory.tsv` (a helper, a `conftest.py`, `tests/levels.py`), or `-`.
  A module that holds tests of both lists is named in both columns: the import is at its top or
  in a test function, and its reader tells which.

Run from the checkout's root, with AFTER and BEFORE each a folder that holds a copy of `tests/`
(`git archive 887ac9dae tests | tar -x -C AFTER`, and `887ac9dae^` for BEFORE):
`.venv/bin/python -I -B PATH/shared.py AFTER BEFORE > PATH/shared.tsv`.
"""

import ast
import importlib.util
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from types import ModuleType

HERE = Path(__file__).resolve().parent
LENS = HERE.parent / "2026-12-11-tests-cut-to-breaks-worth-catching"
INVENTORY = HERE / "inventory.tsv"
BEFORE = HERE / "before.tsv"
TESTS = "tests"
HEAD = "module\tchange\tnames\tby the suite\tby others"
NONE = "-"
USAGE = "usage: shared.py AFTER BEFORE, each a folder that holds a copy of tests/"
# The folders a run names: the copy of 887ac9dae and the copy of its parent.
FOLDERS = 2


@dataclass(slots=True)
class Uses:
    """Who imports one module of `tests/`: the names the suite's tests take, and the modules."""

    names: set[str] = field(default_factory=set)
    suite: set[str] = field(default_factory=set)
    others: set[str] = field(default_factory=set)


def inventory_module() -> ModuleType:
    """The lens task's `inventory.py`, loaded by its path: `-I` keeps its folder off the path."""
    path = LENS / "inventory.py"
    spec = importlib.util.spec_from_file_location("inventory", path)
    if spec is None or spec.loader is None:
        raise SystemExit(f"{path} cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def modules_of(ids: set[str]) -> set[str]:
    """The module of each test id, `PATH` of `PATH::NAME`."""
    return {test.split("::", 1)[0] for test in ids}


def listed(path: Path) -> set[str]:
    """The ids of a list beside this file."""
    texts = path.read_text(encoding="utf-8").splitlines()
    return {text.strip() for text in texts if text.strip()}


def changes(after: Path, before: Path, files: list[Path]) -> dict[str, str]:
    """`added` or `changed` for each Python file of the copy `after` that the copy `before` does
    not hold as it is, by its path from the folder that holds `tests/`."""
    found: dict[str, str] = {}
    for file in files:
        path = file.relative_to(after).as_posix()
        old = before / path
        if not old.is_file():
            found[path] = "added"
        elif old.read_bytes() != file.read_bytes():
            found[path] = "changed"
    return found


def uses_of(
    after: Path, changed: dict[str, str], inventory: ModuleType
) -> dict[str, Uses]:
    """Who imports each module that the suite added or changed, by the module's path."""
    tests = after / TESTS
    files = inventory.python_files(tests)
    modules = {
        inventory.dotted(tests, file): file.relative_to(after).as_posix()
        for file in files
    }
    suite = modules_of(listed(INVENTORY))
    kept = modules_of(listed(BEFORE) & set(inventory.test_ids(tests)))
    uses = {path: Uses() for path in changed}
    for file in files:
        by = file.relative_to(after).as_posix()
        for node in ast.walk(ast.parse(file.read_bytes())):
            for path, name in inventory.imported(node, modules):
                if path not in uses or path == by:
                    continue
                if by in suite:
                    uses[path].names.add(name)
                    uses[path].suite.add(by)
                if by in kept or by not in suite:
                    uses[path].others.add(by)
    return uses


def lines(after: Path, before: Path) -> list[str]:
    """The header and one line for each module that a test of the suite imports."""
    inventory = inventory_module()
    changed = changes(after, before, inventory.python_files(after / TESTS))
    uses = uses_of(after, changed, inventory)
    return [
        HEAD,
        *(
            "\t".join(
                (
                    path,
                    changed[path],
                    ",".join(sorted(use.names)),
                    ",".join(sorted(use.suite)),
                    ",".join(sorted(use.others)) or NONE,
                )
            )
            for path, use in sorted(uses.items())
            if use.suite
        ),
    ]


def main(arguments: list[str]) -> int:
    """Print the lines of `shared.tsv` for the two copies the arguments name."""
    if len(arguments) != FOLDERS:
        print(USAGE, file=sys.stderr)
        return 2
    after, before = (Path(one).resolve() for one in arguments)
    if not (after / TESTS).is_dir() or not (before / TESTS).is_dir():
        print(USAGE, file=sys.stderr)
        return 2
    for line in lines(after, before):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
