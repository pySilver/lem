"""Which levels a landing runs for a task's diff, and the last line that says so: the six fast
levels always, journeys for `tests/journeys/`, browser for what the browser cases open, every
level for a change of the test entry or a diff the landing cannot read; and the diff as git gives
it against `origin/BASE` of the main checkout's settings."""

from pathlib import Path

import pytest

import levels
from fakes.repo import run_git

FAST = "gates, unit, model, histories, contract, hooks"
# The site as zensical.toml of this checkout keeps it: the maintainer's files of docs/ are off it.
SITE = levels.Site(
    "docs",
    ("/plans/", "/backlog/", "/rulings/", "/free-hour.md", "/assets/eslint.config.mjs"),
)
GREEN = levels.Ended(
    "gates",
    0,
    {
        "collected": 5,
        "passed": 4,
        "skipped": 1,
        "failed": 0,
        "uncollected": 0,
        "problems": 0,
    },
)


def choice_of(*paths: str) -> levels.Choice:
    """The levels a landing runs for a diff against origin/main that changes `paths`."""
    return levels.chosen(levels.Diff("origin/main", paths), SITE)


def test_a_diff_that_reaches_no_slow_level_runs_the_six_fast_levels_only() -> None:
    choice = choice_of("skills/lem/stages/land.md")
    assert choice.names == (
        "gates",
        "unit",
        "model",
        "histories",
        "contract",
        "hooks",
    )
    assert choice.left == ("journeys", "browser")
    # A change of the app alone reaches neither: the full run before a release runs them.
    assert choice_of("src/lem/app/landing/merge.py") == choice


def test_only_a_diff_of_the_journeys_folder_adds_journeys() -> None:
    choice = choice_of("tests/journeys/test_night.py", "src/lem/app/landing/merge.py")
    assert choice.names == (*levels.FAST, "journeys")
    assert choice.reached == (("journeys", ("tests/journeys/test_night.py",)),)
    assert choice.left == ("browser",)
    # A folder whose name only starts the same is not the journeys folder.
    assert choice_of("tests/journeys_old.py").reached == ()


@pytest.mark.parametrize(
    "path",
    [
        "skills/lem/assets/board.css",
        "skills/lem/assets/vendor/board-app.js",
        "tools/board-kit/src/app.js",
        "src/lem/board/pages/render.py",
        "src/lem/cli/ask/html.py",
        "skills/lem-ask/runtime/ask.js",
        "skills/lem-ask/runtime/ask.css",
        "skills/lem-ask/templates/pick.json",
        "src/lem/addons/peers/routes.py",
        "tests/browser/test_type.py",
        "tests/unit/board/pages/browser.js",
        "tests/unit/guides/built.py",
        "tests/contract/agterm_standin.py",
        "skills/lem/harness/claude-code/take-screenshot.md",
        "docs/board.md",
        "docs/assets/lem-site.css",
        "landing/index.html",
        "overrides/main.html",
        "zensical.toml",
        "assets/lem.svg",
        ".github/workflows/pages.yml",
        "uv.lock",
        "pyproject.toml",
    ],
)
def test_a_diff_of_what_the_browser_cases_open_adds_browser(path: str) -> None:
    choice = choice_of(path)
    assert choice.names == (*levels.FAST, "browser")
    assert choice.reached == (("browser", (path,)),)
    assert choice.left == ("journeys",)


@pytest.mark.parametrize(
    "path",
    [
        "docs/plans/2026-11-29-landing-check-in-two-tiers.md",
        "docs/backlog/a-defect.md",
        "docs/rulings/rulings.md",
        "docs/free-hour.md",
        "docs/assets/eslint.config.mjs",
        "skills/lem-ask/SKILL.md",
        "tests/contract/test_agterm_remote.py",
        "package-lock.json",
        "tests/unit/guides/test_close.py",
        "src/lem/store/tasks.py",
    ],
)
def test_a_file_the_browser_cases_never_open_adds_no_browser(path: str) -> None:
    assert choice_of(path).reached == ()


def test_the_last_line_names_the_files_that_brought_in_each_slow_level() -> None:
    pages = [f"docs/page{n}.md" for n in range(5)]
    choice = choice_of("tests/journeys/test_night.py", "docs/board.md", *pages)
    assert levels.landing_line([GREEN], choice, 0) == (
        "total: collected 5, passed 4, skipped 1, failed 0; "
        f"ran {FAST}, journeys (reached by tests/journeys/test_night.py), "
        "browser (reached by docs/board.md, docs/page0.md, docs/page1.md and 3 more); "
        "against origin/main"
    )
    assert levels.landing_line([GREEN], choice_of("docs/board.md"), 0) == (
        "total: collected 5, passed 4, skipped 1, failed 0; "
        f"ran {FAST}, browser (reached by docs/board.md); not reached: journeys; "
        "against origin/main"
    )


@pytest.mark.parametrize(
    "path",
    [
        "tests/levels.py",
        "tests/__main__.py",
        "tests/conftest.py",
        "tests/fakes/repo.py",
        "tests/fixtures/board/moments.py",
    ],
)
def test_a_diff_of_the_test_entry_runs_every_level_and_says_why(path: str) -> None:
    choice = choice_of(path, "skills/lem/stages/land.md")
    assert choice.names == (*levels.FAST, "journeys", "browser")
    assert choice.left == ()
    assert levels.landing_line([GREEN], choice, 0) == (
        "total: collected 5, passed 4, skipped 1, failed 0; "
        f"ran {FAST}, journeys, browser; "
        f"every level ran: the diff changes the test entry ({path})"
    )


def test_a_diff_the_landing_cannot_read_runs_every_level_and_says_what_repairs_it() -> (
    None
):
    why = (
        "it could not read the base origin/main (git merge-base: fatal: Not a valid "
        "object name origin/main), and git fetch origin repairs that"
    )
    choice = levels.chosen(levels.Diff("origin/main", None, why), SITE)
    assert choice.names == (*levels.FAST, "journeys", "browser")
    assert levels.landing_line([GREEN], choice, 0) == (
        "total: collected 5, passed 4, skipped 1, failed 0; "
        f"ran {FAST}, journeys, browser; every level ran: {why}"
    )


def test_the_last_line_names_the_levels_that_ran_and_the_slow_levels_left_out() -> None:
    unit = levels.Ended("unit", 1, {**(GREEN.counts or {}), "failed": 2})
    choice = choice_of("skills/lem/stages/land.md")
    assert levels.landing_line([GREEN, unit], choice, 0) == (
        "total: collected 10, passed 8, skipped 2, failed 2 (unit 2); "
        f"ran {FAST}; not reached: journeys, browser; against origin/main"
    )
    # A wait for the browser lock is named when it was one.
    browser = choice_of("docs/board.md")
    assert levels.landing_line([GREEN], browser, 0.4).endswith("against origin/main")
    assert levels.landing_line([GREEN], browser, 75.4).endswith(
        "; against origin/main; waited 75 s for the browser lock"
    )
    # A chosen level whose folder is gone has no result.
    gone = levels.Ended("browser", 1, why="no folder")
    assert gone.failed
    assert levels.landing_line([GREEN, gone], browser, 0).startswith(
        "total: collected 5, passed 4, skipped 1, failed 0, no result 1 (browser); "
    )


def test_exclude_docs_keeps_a_file_off_the_site_as_an_ignore_file_does() -> None:
    site = levels.Site("docs", ("/plans/", "drafts/", "*.tmp", "/assets/x.js", "notes"))
    for path, shown in (
        ("docs/board.md", True),
        ("docs/plans/a.md", False),
        ("docs/guide/plans/a.md", True),
        ("docs/plans", True),
        ("docs/drafts/a.md", False),
        ("docs/guide/drafts/a.md", False),
        ("docs/guide/a.tmp", False),
        ("docs/assets/x.js", False),
        ("docs/assets/y/x.js", True),
        ("docs/notes/a.md", False),
        ("docs/notes", False),
        ("docsplans/a.md", False),
        ("landing/plans/a.md", False),
    ):
        assert levels.on_site(path, site) is shown, path


def test_the_site_is_read_from_zensical_toml(tmp_path: Path) -> None:
    assert levels.site_of(tmp_path) == levels.Site()
    (tmp_path / "zensical.toml").write_text(
        '[project]\ndocs_dir = "guides"\nexclude_docs = """\n/plans/\n# a note\n\n/x.md\n"""\n'
    )
    assert levels.site_of(tmp_path) == levels.Site("guides", ("/plans/", "/x.md"))
    (tmp_path / "zensical.toml").write_text(
        '[project]\nexclude_docs = """\n/plans/\n!/plans/shown.md\n"""\n'
    )
    assert levels.site_of(tmp_path) == levels.Site()
    (tmp_path / "zensical.toml").write_text("[project")
    assert levels.site_of(tmp_path) == levels.Site()
    assert levels.site_of(Path(__file__).parents[3]) == SITE


def repository(folder: Path, base: str | None = "main") -> Path:
    """A main checkout whose settings name `base` (no `[branch]` when None), with one commit."""
    folder.mkdir()
    run_git(folder, "init", "--quiet", "--initial-branch", "trunk")
    (folder / ".lem").mkdir()
    branch = "" if base is None else f'[branch]\nbase = "{base}"\n'
    (folder / ".lem" / "settings.toml").write_text(branch)
    (folder / "a.md").write_text("one\n")
    (folder / "old.md").write_text("moved\n")
    run_git(folder, "add", ".")
    run_git(folder, "commit", "--quiet", "-m", "base")
    return folder


def test_the_diff_is_read_against_origin_base_of_the_main_checkouts_settings(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checkout = repository(tmp_path / "checkout")
    run_git(checkout, "update-ref", "refs/remotes/origin/main", "HEAD")
    worktree = tmp_path / "worktree"
    run_git(checkout, "worktree", "add", "--quiet", "-b", "task", str(worktree))
    # The worktree's own settings name its own branch, which the landing does not read.
    (worktree / ".lem" / "settings.toml").write_text('[branch]\nbase = "task"\n')
    (worktree / "a.md").write_text("two\n")
    run_git(worktree, "mv", "old.md", "new.md")
    run_git(worktree, "commit", "--quiet", "-am", "the task")
    assert levels.main_checkout(worktree) == checkout.resolve()
    diff = levels.diff_of(worktree)
    assert (diff.base, diff.why) == ("origin/main", "")
    # A moved file counts at both of its paths.
    assert sorted(diff.paths or ()) == [
        ".lem/settings.toml",
        "a.md",
        "new.md",
        "old.md",
    ]
    # Git's variables that aim it at the main checkout do not reach the reads of the diff.
    monkeypatch.setenv("GIT_DIR", str(checkout / ".git"))
    monkeypatch.setenv("GIT_WORK_TREE", str(checkout))
    assert levels.diff_of(worktree) == diff


def test_a_diff_with_no_base_to_read_names_why_and_what_repairs_it(
    tmp_path: Path,
) -> None:
    checkout = repository(tmp_path / "checkout")
    diff = levels.diff_of(checkout)
    assert (diff.base, diff.paths) == ("origin/main", None)
    assert diff.why.startswith(
        "it could not read the base origin/main (git merge-base: "
    )
    assert diff.why.endswith("), and git fetch origin repairs that")
    bare = repository(tmp_path / "bare", base=None)
    unread = levels.diff_of(bare)
    assert unread.paths is None
    assert unread.why.startswith(
        f"it could not read branch.base of {bare.resolve() / '.lem' / 'settings.toml'} "
    )
    assert unread.why.endswith("and a [branch] base in that file repairs that")
    outside = tmp_path / "outside"
    outside.mkdir()
    assert levels.main_checkout(outside) is None
    assert levels.diff_of(outside).why == (
        f"it could not read the base, since git finds no repository at {outside}"
    )
