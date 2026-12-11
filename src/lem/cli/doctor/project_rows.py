"""The rows about the repository the check runs in, which never fail the check: the permission
mode a builder meets there, Lem's plugin when it is installed for the user and so loads in every
repository, and the project's test commands, which the load fence holds while the machine is
loaded.

Lem assumes that Claude Code runs in auto mode (the owner, 2026-11-18: "we assume that automode is
used in codex and claude code"). `bypassPermissions` and `auto` take effect from the user's
settings only, never from a repository's (code.claude.com/docs/en/settings-reference,
`permissions.defaultMode`, read through ctx7 on 2026-11-17).

The test commands are `[checks] tests` of the settings in force for the main checkout, whose team's
file is the one the base has (`settings/base.py`), as the load fence's hook reads it
(`hooks/team_file.py`): a task's branch does not change them.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lem.adapters import claude_installs
from lem.adapters.claude_checkouts import files_of, main_checkout, roots, table_of
from lem.cli.doctor.mode_words import MEETS, SILENT, TO_AUTO, UNKNOWN
from lem.cli.doctor.row import PROJECT, Row
from lem.settings.load import onboarded, settings_of

if TYPE_CHECKING:
    from lem.cli.doctor.look import Look

TEAM = Path(".lem") / "settings.toml"
NO_TESTS = "the project names no test commands, so the load fence holds no test run"


def mode_of(home: Path, root: Path) -> tuple[str, Path | None]:
    """The mode a new session starts in, in the repository `root`, and the file that says
    it."""
    user = files_of(home, None)[0]
    for path in files_of(home, root):
        permissions = table_of(path).get("permissions")
        said = permissions.get("defaultMode") if isinstance(permissions, dict) else None
        if isinstance(said, str) and (said not in SILENT or path == user):
            return said, path
    return "default", None


def meets_said(mode: str) -> str:
    """What a builder in the background meets in `mode`, and the line to change."""
    if mode == "auto":
        return (
            "a builder asks nobody; the classifier may still refuse a step, which the owner "
            "then runs himself"
        )
    if mode in SILENT:
        return "a builder asks nobody"
    meets = MEETS.get(mode, UNKNOWN)
    return (
        f"{meets}. {TO_AUTO}. Until then, the allow rules that /lem init offers for "
        ".claude/settings.local.json hold Lem's commands, git's and the checks'"
    )


def mode_rows(look: Look) -> tuple[Row, ...]:
    """The permission mode a builder in the background meets in this repository; no row
    outside one."""
    here = roots(look.folder)
    if not here:
        return ()
    mode, source = mode_of(look.home, here[0])
    detail = (
        f"{mode}, from {source}" if source else "default: no settings file names one"
    )
    return (
        Row(
            name="permission mode",
            need=PROJECT,
            found=mode in SILENT,
            detail=detail,
            used_for=(
                "Lem assumes that Claude Code runs in auto mode: the builders and the leads "
                "run in the background, and a permission prompt stops the task until someone "
                "answers in the task's session"
            ),
            without_it=meets_said(mode),
        ),
    )


def scope_rows(look: Look) -> tuple[Row, ...]:
    """A row when Lem's plugin is installed for the user, and so loads in every repository of
    the machine; none otherwise."""
    users = [
        one
        for one in claude_installs.installs(look.home)
        if one.name == "lem" and not one.project
    ]
    if not users:
        return ()
    key = users[0].key
    return (
        Row(
            name="lem plugin scope",
            need=PROJECT,
            found=False,
            detail=f"{key} is installed for the user, so every repository on this machine "
            "loads it",
            used_for=(
                "Lem's skills, its builder and its correction hook, which belong to the "
                "repositories that use Lem"
            ),
            without_it=(
                "the skills and the hook load in every repository; the hook in a repository with "
                "no .lem/settings.toml writes nothing and costs about a tenth of a second a "
                "message (a median of 99.4 ms over 20 runs, Python 3.15.2, one Mac, 2026-11-17). "
                f"`claude plugin uninstall {key} --scope user` removes that install; then "
                f"`claude plugin install {key} --scope project` in each repository that uses Lem"
            ),
        ),
    )


def fence_rows(look: Look) -> tuple[Row, ...]:
    """In a repository where Lem is set up: the starts of the test commands the load fence
    holds, or that the project names none; no row in another place."""
    root = main_checkout(look.folder)
    if root is None or not onboarded(root):
        return ()
    tests = settings_of(root, look.environ).settings.checks.tests
    listed = ", ".join(f"`{entry}`" for entry in tests)
    return (
        Row(
            name="test commands",
            need=PROJECT,
            found=bool(tests),
            detail=listed or NO_TESTS,
            used_for=(
                "the load fence: a Bash command of a task's agent that starts with one of "
                "these goes through `lem fence -- COMMAND`, which waits for a place of the "
                "test runs (load.slots), and for its load below load.start"
            ),
            without_it=(
                "a test run of a task's agent takes no place, and starts beside the landings' "
                "checks at any load. "
                f"The owner adds `tests` under [checks] in {TEAM}: the start of each command "
                "that runs the tests, without the words that pick a part of the suite, as "
                '"uv run pytest" for the check `uv run pytest tests` or "go test" for '
                "`go test ./...`"
            ),
        ),
    )
