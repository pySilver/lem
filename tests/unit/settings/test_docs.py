"""`docs/settings.md` says what the structs hold: one row for each key of each file, each
default as the struct has it, and the files where each table is valid as `places.py` has
them."""

import re
import tomllib
from pathlib import Path

import msgspec
import pytest

from lem.settings import described, places
from lem.settings.machine import Machine
from lem.settings.personal import Home, Local
from lem.settings.places import Scope
from lem.settings.team import Team

PAGE = Path(__file__).resolve().parents[3] / "docs" / "settings.md"
# A row of a table of settings: its keys in backticks, its default, and its use.
ROW = re.compile(
    r"^\| (`[a-z_]+\.[A-Za-z_]+`(?:, `[a-z_]+\.[A-Za-z_]+`)*) \| ([^|]+) \|",
    re.MULTILINE,
)
KEY = re.compile(r"`([a-z_]+\.[A-Za-z_]+)`")
# The heading of each file's part of the page.
PARTS = (
    (Team, "## `.lem/settings.toml`"),
    (Local, "## `.lem/settings.local.toml`"),
    (Home, "## `~/.config/lem/settings.toml`"),
    (Machine, "## `~/.config/lem/machine.toml`"),
)
COLUMNS = (Scope.machine, Scope.home, Scope.team, Scope.local)
# The word a row writes in the place of a key, for each table with no fixed keys.
FREE_KEYS = {"peers": "HOST", "built": "PATH"}


def part(heading: str) -> str:
    """The text of the page under `heading`, to the next heading of its level."""
    text = PAGE.read_text(encoding="utf-8")
    start = text.index(heading) + len(heading)
    end = text.find("\n## ", start)
    return text[start : end if end > 0 else None]


def keys_of(shape: type) -> set[str]:
    """Every `table.key` of a file's struct; `peers.HOST` and `built.PATH` for a table with no
    fixed keys."""
    found = set()
    for field in msgspec.structs.fields(shape):
        keys = described.keys_of(shape, field.name)
        free = {f"{field.name}.{FREE_KEYS[field.name]}"} if not keys else set()
        found |= {f"{field.name}.{key}" for key in keys} or free
    return found


def rows(heading: str) -> dict[str, str]:
    """Each key the part names, with the default its row gives."""
    return {
        key: default.strip()
        for keys, default in ROW.findall(part(heading))
        for key in KEY.findall(keys)
    }


@pytest.mark.parametrize(
    ("shape", "heading"), PARTS, ids=("team", "local", "home", "machine")
)
def test_each_file_has_a_row_for_each_key_of_its_struct(
    shape: type, heading: str
) -> None:
    named = set(rows(heading))
    tables = part(heading)
    if shape is Local:
        named = {
            f"{table}.{key}"
            for table in ("seats", "naps", "state", "branch")
            for key in described.keys_of(Local, table)
        }
        assert all(
            f"`[{table}]`" in tables for table in ("seats", "naps", "state", "branch")
        )
    assert named == keys_of(shape)


@pytest.mark.parametrize(
    ("shape", "heading"), PARTS[:1] + PARTS[2:], ids=["team", "home", "machine"]
)
def test_each_default_the_page_gives_is_the_structs(shape: type, heading: str) -> None:
    defaults = msgspec.json.decode(msgspec.json.encode(shape()))
    for key, default in rows(heading).items():
        table, name = key.split(".")
        written = re.fullmatch(r"`([^`]+)`", default)
        if not written or table not in defaults or name not in defaults[table]:
            continue
        given = tomllib.loads(f"value = {written[1]}")["value"]
        assert given == defaults[table][name], key


def test_the_page_says_where_each_table_is_valid_as_the_places_do() -> None:
    table = part("## Where each table is valid")
    found = {}
    for line in table.splitlines():
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != len(COLUMNS) + 1 or not cells[0].startswith("`["):
            continue
        valid = tuple(
            scope
            for scope, cell in zip(COLUMNS, cells[1:], strict=True)
            if cell != "no"
        )
        found |= dict.fromkeys(re.findall(r"`\[([a-z_]+)\]`", cells[0]), valid)
    assert found == {
        name: tuple(scope for scope in COLUMNS if scope in valid)
        for name, valid in places.TABLES
    }


def test_only_the_import_guides_name_project_toml() -> None:
    root = PAGE.parents[1]
    texts = [*root.glob("skills/**/*.md"), *root.glob("docs/*.md"), root / "README.md"]
    # The docs tell no history: only the stage that takes a file of Lem 0.3 names it.
    import_guides = {root / "skills/lem/stages/init.md"}
    named = [
        path
        for path in texts
        if re.search(r"project\.toml", path.read_text(encoding="utf-8"))
    ]
    assert set(named) == import_guides
    assert all(
        "project.local.toml" not in path.read_text(encoding="utf-8") for path in texts
    )


def test_the_page_names_the_four_files_and_whose_each_is() -> None:
    table = part("## The four files")
    named = re.findall(r"^\| `([^`]+)` \| ([^|]+) \|", table, re.MULTILINE)
    assert [name for name, _ in named] == [
        ".lem/settings.toml",
        ".lem/settings.local.toml",
        "~/.config/lem/settings.toml",
        "~/.config/lem/machine.toml",
    ]
    assert places.TEAM.as_posix() == named[0][0]
    assert places.LOCAL.as_posix() == named[1][0]


# What the section of `[built]` says, each fact a pattern within one sentence of its text.
BUILT_FACTS = (
    ("optional", r"table is optional[^.]*empty when no file names it"),
    ("init writes none", r"`/lem init` writes no line of it"),
    (
        "only at a landing",
        r"no question[^.]*only[^.]*worktree of a task[^.]*rebase of its landing",
    ),
    (
        "never the developer's own",
        r"no command at a rebase or a merge that you do yourself",
    ),
    ("several lines", r"command can be on more than one line"),
    (
        "a failure stops",
        r"stops the rebase[^.]*builder repairs the conflict[^.]*command fails",
    ),
)


def built_section() -> str:
    """The section of `[built]`, to the next heading of its level."""
    text = part("## `.lem/settings.toml`")
    heading = "### `[built]`"
    start = text.index(heading) + len(heading)
    return text[start : text.index("\n### ", start)]


@pytest.mark.parametrize(
    "pattern", [fact for _, fact in BUILT_FACTS], ids=[name for name, _ in BUILT_FACTS]
)
def test_the_section_of_built_says_when_lem_runs_a_command(pattern: str) -> None:
    assert re.search(pattern, " ".join(built_section().split()))


def test_the_section_of_built_gives_the_board_app_and_its_command() -> None:
    example = re.search(r"```toml\n(.*?)```", built_section(), re.DOTALL)
    assert example
    built = tomllib.loads(example[1])["built"]
    command = built["skills/lem/assets/vendor/board-app.js"]
    assert "tools/board-kit" in command
    assert "run build" in command


def test_the_row_of_checks_tests_names_its_default_and_the_fence_command() -> None:
    found = [
        line
        for line in part("## `.lem/settings.toml`").splitlines()
        if line.startswith("| `checks.tests` |")
    ]
    assert len(found) == 1, "the page has one row of `checks.tests`"
    assert rows("## `.lem/settings.toml`")["checks.tests"] == "`[]`"
    assert "`lem fence -- COMMAND`" in found[0]
    assert "`load.start`" in found[0]
