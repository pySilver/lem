"""The inventory of the cut: each `def test_*` of `tests/`, and the shared files of `tests/`.

`list` prints each test function of the `tests/` tree as `PATH::NAME`, or `PATH::CLASS::NAME` for
a method, PATH relative to the folder that holds `tests/`, one line each, sorted. It reads the
files by an AST walk and imports none: a function or method at the top of a module or of a class
(a class inside a class too), sync or async, whose name starts with `test_`. A base suite whose
methods run through subclasses in other modules (`tests/contract/suites/git.py` on the base) is
listed once, by its own class. `inventory.tsv` beside this file is its output on the task's base,
21a8bf27f, read from a copy of the base's `tests/` tree: `list FOLDER` reads `FOLDER/tests` in
the place of the checkout's.

`shared` prints, as tab-separated lines under a header, each file of `tests/` that another
task of the plan has to keep while code outside its folders needs it:

- `import`: a file of the folders of tasks 2 to 6 that a module of another task's folders
  imports, with the names it imports (`*` for the whole module);
- `path`: a file of `tests/` that a module of `tests/` names in a string, as a path that ends
  in the file's path under `tests/` (`"tests/unit/texts/word_limits.toml"`), as the file's own
  name or a path below the reader's folder (`HERE / "old" / "task.json"`), or as its dotted
  module with a dot in it (`"contract.gh_issues_standin"`). A string that names a file is not
  always a read of it (a test may name a path as the data of a diff): the line gives the
  string, and its reader decides.

The files of task 7 (`tests/fakes/`, `tests/fixtures/`, `tests/conftest.py`, the modules at the
root of `tests/`) are shared by definition, so `shared` lists no import of them; `tests/ledger/`
is a folder of no plan task, and shows as `-`.

Run from the checkout's root: `.venv/bin/python -I -B PATH/inventory.py list [FOLDER]` (or
`shared`). For the base, `git archive 21a8bf27f tests | tar -x -C FOLDER` makes the copy.
"""

import ast
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Iterator

# The checkout's root: this file is `docs/plans/FOLDER/inventory.py`.
ROOT = Path(__file__).resolve().parents[3]
TESTS = "tests"
# The folders of each cut task of the plan, below `tests/`, by the task's number.
TASKS = (
    ("2", ("unit/landing",)),
    (
        "3",
        (
            "model",
            "histories",
            "contract",
            "journeys",
            "browser",
            "hooks",
            "release",
            "gates.py",
        ),
    ),
    ("4", ("unit/task", "unit/owner", "unit/criteria", "unit/asks", "unit/sessions")),
    ("5", ("unit/settings", "unit/addons", "unit/core", "unit/cli")),
    (
        "6",
        ("unit/board", "unit/scan", "unit/guides", "unit/texts", "unit/plannotator"),
    ),
    ("7", ("fakes", "fixtures", "conftest.py")),
)
# The task of a module at the root of `tests/`, and of a file of no folder above.
ROOT_TASK = "7"
NO_TASK = "-"
SHARED_HEAD = "file\ttask\tkind\tby\tby task\tnames"


def test_ids(tests: Path) -> list[str]:
    """Each `def test_*` of the `tests/` tree, as `PATH::[CLASS::]NAME`, sorted, PATH from the
    folder that holds `tests`."""
    top = tests.resolve().parent
    found = [
        "::".join((module.resolve().relative_to(top).as_posix(), *where))
        for module in python_files(tests)
        for where in tests_of(ast.parse(module.read_bytes()).body, ())
    ]
    return sorted(found)


def tests_of(body: list[ast.stmt], outer: tuple[str, ...]) -> Iterator[tuple[str, ...]]:
    """The test functions of a module's or a class's body, each with its classes before it."""
    for node in body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            if node.name.startswith("test_"):
                yield (*outer, node.name)
        elif isinstance(node, ast.ClassDef):
            yield from tests_of(node.body, (*outer, node.name))


def python_files(tests: Path) -> list[Path]:
    """The Python files of `tests/`, with no cache folder."""
    return sorted(
        found for found in tests.rglob("*.py") if "__pycache__" not in found.parts
    )


def relative(path: Path) -> str:
    """A path of the checkout as git shows it, from the checkout's root."""
    return path.resolve().relative_to(ROOT).as_posix()


def task_of(path: str) -> str:
    """The plan task whose folders hold `path`, a path from the checkout's root."""
    inside = PurePosixPath(path).relative_to(TESTS)
    for task, places in TASKS:
        for place in places:
            if inside == PurePosixPath(place) or inside.is_relative_to(place):
                return task
    return ROOT_TASK if len(inside.parts) == 1 else NO_TASK


@dataclass(frozen=True, slots=True)
class Use:
    """One file of `tests/` that a module of `tests/` needs: by an import, or by its path."""

    file: str
    kind: str
    by: str
    names: str

    def line(self) -> str:
        """Its line of `shared.tsv`."""
        return "\t".join(
            (
                self.file,
                task_of(self.file),
                self.kind,
                self.by,
                task_of(self.by),
                self.names,
            )
        )


def shared(tests: Path) -> list[str]:
    """The lines of `shared.tsv`: each import across the plan's tasks, and each path read."""
    modules = {dotted(tests, found): relative(found) for found in python_files(tests)}
    files = [
        relative(found)
        for found in sorted(tests.rglob("*"))
        if found.is_file() and "__pycache__" not in found.parts
    ]
    uses: set[Use] = set()
    for module in python_files(tests):
        tree = ast.parse(module.read_bytes())
        by = relative(module)
        uses.update(imports_across(tree, by, modules))
        uses.update(paths_named(tree, by, files, modules))
    return [SHARED_HEAD, *sorted(use.line() for use in uses)]


def dotted(tests: Path, module: Path) -> str:
    """The name a module of `tests/` is imported by, with `tests/` first on `sys.path`."""
    parts = module.relative_to(tests).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def imports_across(tree: ast.Module, by: str, modules: dict[str, str]) -> set[Use]:
    """The files of tasks 2 to 6 that the module `by` imports from another task's folders."""
    names: dict[str, set[str]] = {}
    for node in ast.walk(tree):
        for file, name in imported(node, modules):
            names.setdefault(file, set()).add(name)
    return {
        Use(file, "import", by, ",".join(sorted(named)))
        for file, named in names.items()
        if file != by and task_of(file) not in {task_of(by), ROOT_TASK}
    }


def imported(node: ast.AST, modules: dict[str, str]) -> list[tuple[str, str]]:
    """Each module of `tests/` that one import statement reads, with the name it takes."""
    if isinstance(node, ast.Import):
        return [
            (modules[alias.name], "*") for alias in node.names if alias.name in modules
        ]
    if not isinstance(node, ast.ImportFrom) or node.level or node.module is None:
        return []
    found: list[tuple[str, str]] = []
    for alias in node.names:
        whole = f"{node.module}.{alias.name}"
        if whole in modules:
            found.append((modules[whole], "*"))
        elif node.module in modules:
            found.append((modules[node.module], alias.name))
    return found


def paths_named(
    tree: ast.Module, by: str, files: list[str], modules: dict[str, str]
) -> set[Use]:
    """The files of `tests/` that the module `by` names in a string, as `shared` says."""
    folder = PurePosixPath(by).parent
    uses: set[Use] = set()
    for text in strings(tree):
        for file in files:
            if file != by and names_file(text, file, folder):
                uses.add(Use(file, "path", by, text))
        if "." in text and text in modules and modules[text] != by:
            uses.add(Use(modules[text], "path", by, text))
    return uses


def strings(tree: ast.Module) -> set[str]:
    """Each string constant of a module, an f-string's literal parts too, of two marks or more."""
    return {
        node.value.strip()
        for node in ast.walk(tree)
        if isinstance(node, ast.Constant)
        and isinstance(node.value, str)
        and len(node.value.strip()) > 1
        and "\n" not in node.value.strip()
    }


def names_file(text: str, file: str, folder: PurePosixPath) -> bool:
    """Whether `text` names `file`: by its path under `tests/`, or below the reader's folder."""
    path = PurePosixPath(file)
    if text == file or text.endswith(f"/{file}"):
        return True
    under_tests = path.relative_to(TESTS).as_posix()
    if "/" in under_tests and (text == under_tests or text.endswith(f"/{under_tests}")):
        return True
    if not path.is_relative_to(folder):
        return False
    return text in {path.relative_to(folder).as_posix(), path.name}


def main(arguments: list[str]) -> int:
    """Print the list of `list`, of the checkout or of FOLDER, or the lines of `shared`."""
    commands = {"list": test_ids, "shared": shared}
    if not arguments or arguments[0] not in commands:
        print("usage: inventory.py list [FOLDER] | shared", file=sys.stderr)
        return 2
    folders = [Path(one) for one in arguments[1:]]
    if len(folders) > 1 or (folders and arguments[0] != "list"):
        print("usage: inventory.py list [FOLDER] | shared", file=sys.stderr)
        return 2
    for line in commands[arguments[0]]((folders[0] if folders else ROOT) / TESTS):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
