"""Which levels a landing chooses for a task's diff, and the last line that says what ran: the
six fast levels always, journeys for `tests/journeys/`, browser for what the browser cases open,
every level for a change of the test entry or a diff the landing cannot read; each level's
counts, and after a stop at a failed level each failed case, each level with no result and each
level that did not run; the note at the line's end of each changed text for agents over its soft
word limit, and of the sum over the total; and the diff as git gives it against `origin/BASE` of
the main checkout's settings."""

import ast
from pathlib import Path

import pytest

import levels
import words
from fakes.repo import run_git

TESTS = Path(__file__).resolve().parents[2]
# The site's case files of the browser level, which criterion 1 of the plan names.
SITE_CASE_FILES = (
    "test_site_charts.py",
    "test_site_layout.py",
    "test_site_opening.py",
    "test_site_scheme.py",
)
# The site as zensical.toml of this checkout keeps it: the maintainer's files of docs/ are off it.
SITE = levels.Site(
    "docs",
    ("/plans/", "/backlog/", "/rulings/", "/free-hour.md", "/assets/eslint.config.mjs"),
)
# A level with one case, which passed, and its counts as the last line gives them.
PASSED = {
    "collected": 1,
    "passed": 1,
    "skipped": 0,
    "failed": 0,
    "uncollected": 0,
    "problems": 0,
}
ONE = "collected 1, passed 1, skipped 0, failed 0"
FAST_RAN = ", ".join(f"{name} ({ONE})" for name in levels.FAST)


def choice_of(*paths: str) -> levels.Choice:
    """The levels a landing runs for a diff against origin/main that changes `paths`."""
    return levels.chosen(levels.Diff("origin/main", paths), SITE)


def green(*names: str) -> list[levels.Ended]:
    """Each of the levels `names` ended with one case, which passed."""
    return [levels.Ended(name, 0, PASSED) for name in names]


def all_green(choice: levels.Choice) -> list[levels.Ended]:
    """Every level of `choice` ended with one case, which passed: a run that did not stop."""
    return green(*choice.names)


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


SITE_PATHS = [
    "docs/install.md",
    "docs/board.md",
    "docs/assets/lem-site.css",
    "docs/assets/vendor/mermaid.min.js",
    "landing/index.html",
    "overrides/main.html",
    "zensical.toml",
    "assets/lem.svg",
    ".github/workflows/pages.yml",
    "tests/unit/guides/built.py",
    "tests/browser/site_server.py",
    "tests/browser/test_site_layout.py",
    "tests/browser/test_site_new.py",
]
BOARD_PATHS = [
    "skills/lem/assets/board.css",
    "skills/lem/assets/vendor/board-app.js",
    "skills/lem/assets/vendor/pele.js",
    "tools/board-kit/src/app.js",
    "src/lem/board/pages/render.py",
    "src/lem/addons/peers/routes.py",
    "tests/browser/test_type.py",
    "tests/browser/test_keys.py",
    "tests/unit/board/pages/browser.js",
    "tests/contract/agterm_standin.py",
    "skills/lem/harness/claude-code/take-screenshot.md",
]
# The files both parts read, and those of the browser level's folder that are no case file of one
# part: a case file pytest collects by another name (`python_files = ["test*.py"]`) and a file
# below a folder of it too, the safe side.
BOTH_PATHS = [
    "uv.lock",
    "pyproject.toml",
    "tests/browser/conftest.py",
    "tests/browser/chromium.py",
    "tests/browser/board_ui.py",
    "tests/browser/server.py",
    "tests/browser/today/marks.json",
    "tests/browser/testkeyboard.py",
    "tests/browser/cases/test_site_more.py",
]


@pytest.mark.parametrize("path", SITE_PATHS)
def test_a_diff_that_reaches_only_the_site_runs_the_sites_browser_cases(
    path: str,
) -> None:
    choice = choice_of(path)
    assert choice.names == (*levels.FAST, "browser")
    assert choice.reached == (("browser", (path,)),)
    assert choice.part == levels.SITE
    assert choice.left == ("journeys", "browser board cases")


@pytest.mark.parametrize("path", BOARD_PATHS)
def test_a_diff_that_reaches_only_the_board_runs_the_boards_browser_cases(
    path: str,
) -> None:
    choice = choice_of(path)
    assert choice.names == (*levels.FAST, "browser")
    assert choice.reached == (("browser", (path,)),)
    assert choice.part == levels.BOARD
    assert choice.left == ("journeys", "browser site cases")


@pytest.mark.parametrize("path", BOTH_PATHS)
def test_a_diff_of_a_file_both_parts_read_runs_the_whole_browser_level(
    path: str,
) -> None:
    choice = choice_of(path)
    assert choice.names == (*levels.FAST, "browser")
    assert choice.reached == (("browser", (path,)),)
    assert choice.part == ""
    assert choice.left == ("journeys",)


@pytest.mark.parametrize(
    "paths",
    [
        ("docs/install.md", "skills/lem/assets/board.css"),
        ("uv.lock",),
        ("pyproject.toml",),
        ("tests/browser/conftest.py",),
        ("tests/browser/board_ui.py",),
        ("docs/install.md", "skills/lem/assets/vendor/pele.js"),
        ("tests/browser/test_site_layout.py", "tests/browser/test_keys.py"),
    ],
)
def test_a_diff_that_reaches_both_parts_or_a_file_both_read_runs_the_whole_level(
    paths: tuple[str, ...],
) -> None:
    choice = choice_of(*paths)
    assert choice.reached == (("browser", tuple(sorted(paths))),)
    assert choice.part == ""
    assert levels.landing_line(all_green(choice), choice, 0) == (
        "total: collected 7, passed 7, skipped 0, failed 0; "
        f"ran {FAST_RAN}, browser ({ONE}, reached by {levels.files_text(sorted(paths))}); "
        "not reached: journeys; against origin/main"
    )


def test_each_part_gives_pytest_its_own_case_files_and_the_whole_level_its_folder() -> (
    None
):
    folder = TESTS / "browser"
    site = [str(folder / name) for name in SITE_CASE_FILES]
    assert levels.browser_part(TESTS, levels.SITE) == site
    board = levels.browser_part(TESTS, levels.BOARD)
    assert board == [str(folder), *(f"--ignore={case}" for case in site)]
    assert levels.browser_part(TESTS, "") == [str(folder)]
    # The board's part leaves out every site case file and no other: pytest collects the rest.
    ignored = {Path(arg.removeprefix("--ignore=")).name for arg in board[1:]}
    collected = {case.name for case in folder.glob("test*.py")} - ignored
    assert ignored == set(SITE_CASE_FILES)
    assert "test_keys.py" in collected
    assert not any(name.startswith("test_site_") for name in collected)
    # The full level, the night's full run on main and `--level browser` run every case.
    full = dict(levels.full_levels(TESTS))
    assert full["browser"] == [str(folder)]
    assert levels.selection(TESTS, "browser", []) == [str(folder)]


def test_a_part_with_no_case_file_or_a_level_with_no_folder_has_nothing_to_collect(
    tmp_path: Path,
) -> None:
    assert levels.browser_part(tmp_path, levels.SITE) is None
    assert levels.browser_part(tmp_path, "") is None
    assert levels.unselected(tmp_path, "browser") == "no folder"
    (tmp_path / "browser").mkdir()
    (tmp_path / "browser" / "test_keys.py").write_text("")
    # pytest given no path would collect every level, so the site's part has no result.
    assert levels.browser_part(tmp_path, levels.SITE) is None
    assert levels.unselected(tmp_path, "browser") == "no case file of its part"
    assert levels.browser_part(tmp_path, levels.BOARD) == [str(tmp_path / "browser")]


def test_the_last_line_names_the_part_of_the_browser_level_that_ran_and_the_part_left() -> (
    None
):
    site = choice_of("docs/install.md")
    assert levels.landing_line(all_green(site), site, 0) == (
        "total: collected 7, passed 7, skipped 0, failed 0; "
        f"ran {FAST_RAN}, browser site cases ({ONE}, reached by docs/install.md); "
        "not reached: journeys, browser board cases; against origin/main"
    )
    board = choice_of("skills/lem/assets/board.css", "tests/journeys/test_night.py")
    assert levels.landing_line(all_green(board), board, 0) == (
        "total: collected 8, passed 8, skipped 0, failed 0; "
        f"ran {FAST_RAN}, journeys ({ONE}, reached by tests/journeys/test_night.py), "
        f"browser board cases ({ONE}, reached by skills/lem/assets/board.css); "
        "not reached: browser site cases; against origin/main"
    )


@pytest.mark.parametrize(
    "path",
    [
        "docs/plans/2026-11-29-landing-check-in-two-tiers.md",
        "docs/backlog/a-defect.md",
        "docs/rulings/rulings.md",
        "docs/free-hour.md",
        "docs/assets/eslint.config.mjs",
        "skills/lem-panel/SKILL.md",
        "src/lem/cli/temp_pages.py",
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
    assert levels.landing_line(all_green(choice), choice, 0) == (
        "total: collected 8, passed 8, skipped 0, failed 0; "
        f"ran {FAST_RAN}, journeys ({ONE}, reached by tests/journeys/test_night.py), "
        f"browser site cases ({ONE}, reached by docs/board.md, docs/page0.md, docs/page1.md "
        "and 3 more); not reached: browser board cases; against origin/main"
    )
    board = choice_of("docs/board.md")
    assert levels.landing_line(all_green(board), board, 0) == (
        "total: collected 7, passed 7, skipped 0, failed 0; "
        f"ran {FAST_RAN}, browser site cases ({ONE}, reached by docs/board.md); "
        "not reached: journeys, browser board cases; against origin/main"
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
    assert levels.landing_line(all_green(choice), choice, 0) == (
        "total: collected 8, passed 8, skipped 0, failed 0; "
        f"ran {FAST_RAN}, journeys ({ONE}), browser ({ONE}); "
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
    assert levels.landing_line(all_green(choice), choice, 0) == (
        "total: collected 8, passed 8, skipped 0, failed 0; "
        f"ran {FAST_RAN}, journeys ({ONE}), browser ({ONE}); every level ran: {why}"
    )


def test_the_last_line_names_the_levels_that_ran_and_the_slow_levels_left_out() -> None:
    choice = choice_of("skills/lem/stages/land.md")
    assert levels.landing_line(all_green(choice), choice, 0) == (
        "total: collected 6, passed 6, skipped 0, failed 0; "
        f"ran {FAST_RAN}; not reached: journeys, browser; against origin/main"
    )
    # A wait for the browser lock is named when it was one.
    browser = choice_of("docs/board.md")
    ran = all_green(browser)
    assert levels.landing_line(ran, browser, 0.4).endswith("against origin/main")
    assert levels.landing_line(ran, browser, 75.4).endswith(
        "; against origin/main; waited 75 s for the browser lock"
    )


# The four failed cases of a unit level, as their result lines name them.
FOUR_FAILED = (
    "unit.core.test_store.test_one",
    "unit.core.test_store.Races.test_two",
    "unit.landing.test_merge.test_three[a]",
    "unit.test_four",
)
UNIT_FAILED = levels.Ended(
    "unit",
    1,
    {**PASSED, "collected": 6, "passed": 2, "failed": 4},
    cases=FOUR_FAILED,
)


def test_a_landing_that_stops_at_unit_names_each_failed_case_and_each_level_after_it() -> (
    None
):
    # The case of criterion 1: the branch changes the case file tests/journeys/landing/
    # test_merge.py and breaks the unit level, and the run stops there.
    choice = choice_of("tests/journeys/landing/test_merge.py")
    ran = [*green("gates"), UNIT_FAILED]
    assert levels.landing_line(ran, choice, 0) == (
        "total: collected 7, passed 3, skipped 0, failed 4 (unit 4); "
        f"ran gates ({ONE}), unit (collected 6, passed 2, skipped 0, failed 4); "
        f"failed: {', '.join(FOUR_FAILED)}; "
        "did not run: model, histories, contract, hooks, "
        "journeys (tests/journeys/landing/test_merge.py); "
        "not reached: browser; against origin/main"
    )


def test_a_failed_case_of_a_folder_beside_its_level_is_named_with_its_level() -> None:
    # The ledger's folder runs in the unit level (`BESIDE`), and its cases' names start with it.
    choice = choice_of("skills/lem/stages/land.md")
    unit = levels.Ended(
        "unit",
        1,
        {**PASSED, "collected": 2, "failed": 1},
        cases=("ledger.test_ledger.test_one",),
    )
    assert "; failed: ledger.test_ledger.test_one (unit); " in levels.landing_line(
        [*green("gates"), unit], choice, 0
    )


def test_a_chosen_level_with_no_folder_has_no_result_and_the_levels_after_it_do_not_run() -> (
    None
):
    choice = choice_of("tests/journeys/test_night.py", "docs/board.md")
    gone = levels.Ended("journeys", 1, why="no folder")
    assert gone.failed
    assert levels.landing_line([*green(*levels.FAST), gone], choice, 0) == (
        "total: collected 6, passed 6, skipped 0, failed 0, no result 1 (journeys); "
        f"ran {FAST_RAN}; no result: journeys (no folder); "
        "did not run: browser site cases (docs/board.md); "
        "not reached: browser board cases; against origin/main"
    )
    # A level whose child left no completed mark names that as its why.
    lost = levels.Ended("model", 0, why=levels.NO_MARK)
    assert levels.landing_line([*green("gates", "unit"), lost], choice, 0) == (
        "total: collected 2, passed 2, skipped 0, failed 0, no result 1 (model); "
        f"ran gates ({ONE}), unit ({ONE}); no result: model (no completed mark); "
        "did not run: histories, contract, hooks, journeys (tests/journeys/test_night.py), "
        "browser site cases (docs/board.md); "
        "not reached: browser board cases; against origin/main"
    )


@pytest.mark.parametrize(
    ("diff", "why"),
    [
        (
            levels.Diff("origin/main", ("tests/levels.py",)),
            "the diff changes the test entry (tests/levels.py)",
        ),
        (
            levels.Diff(
                "origin/main", None, "no base, and git fetch origin repairs that"
            ),
            "no base, and git fetch origin repairs that",
        ),
    ],
)
def test_a_stop_under_every_level_says_every_level_was_chosen_and_why(
    diff: levels.Diff, why: str
) -> None:
    choice = levels.chosen(diff, SITE)
    ran = [*green("gates"), UNIT_FAILED]
    assert levels.landing_line(ran, choice, 0) == (
        "total: collected 7, passed 3, skipped 0, failed 4 (unit 4); "
        f"ran gates ({ONE}), unit (collected 6, passed 2, skipped 0, failed 4); "
        f"failed: {', '.join(FOUR_FAILED)}; "
        "did not run: model, histories, contract, hooks, journeys, browser; "
        f"every level chosen: {why}"
    )


NAP = "skills/lem/stages/nap.md"
PARK = "skills/lem/stages/park.md"
# The soft band of criteria 3 and 4 of docs/plans/2026-12-07-word-limits-are-soft.md: nap.md and
# park.md are both over their soft limits and at or under their ceilings, and so is the sum.
BAND = words.Band(
    {NAP: words.Over(436, 416), PARK: words.Over(700, 600)},
    words.Over(115_300, 115_260),
)
ALL_TEXTS = "all texts for agents 115,300 of 115,260, ceiling 230,520"


def test_a_diff_of_one_text_names_that_text_and_the_sum_and_no_text_it_left_alone() -> (
    None
):
    named = levels.soft_named(BAND, levels.Diff("origin/main", (NAP, "src/lem/cli.py")))
    assert named.texts == {NAP: words.Over(436, 416)}
    assert named.total == words.Over(115_300, 115_260)


def test_a_diff_with_no_text_for_agents_names_nothing() -> None:
    for paths in (("src/lem/cli.py",), ("skills/lem/assets/lem.css", "docs/board.md")):
        named = levels.soft_named(BAND, levels.Diff("origin/main", paths))
        assert named.texts == {}
        assert named.total is None
        assert levels.soft_note(named) == ""


def test_a_diff_the_landing_cannot_read_names_every_text_over_its_limit_and_the_sum() -> (
    None
):
    named = levels.soft_named(BAND, levels.Diff("origin/main", None, "no base"))
    assert named == BAND


def test_a_changed_text_under_its_limit_still_names_the_sum() -> None:
    named = levels.soft_named(
        BAND, levels.Diff("origin/main", ("agents/lem-builder.md",))
    )
    assert named.texts == {}
    assert levels.soft_note(named) == f"over the soft word limit: {ALL_TEXTS}"


def test_the_last_line_ends_with_the_note_of_the_texts_over_their_soft_limit() -> None:
    choice = choice_of("skills/lem/stages/land.md")
    ran = all_green(choice)
    named = levels.soft_named(BAND, levels.Diff("origin/main", (NAP,)))
    assert levels.landing_line(ran, choice, 0, named) == (
        "total: collected 6, passed 6, skipped 0, failed 0; "
        f"ran {FAST_RAN}; not reached: journeys, browser; against origin/main; "
        f"over the soft word limit: {NAP} 436 of 416, ceiling 832; {ALL_TEXTS}"
    )
    # The note comes after the wait for the browser lock, the line's last part before it.
    assert levels.landing_line(ran, choice, 75.4, named).endswith(
        f"; waited 75 s for the browser lock; over the soft word limit: {NAP} 436 of 416, "
        f"ceiling 832; {ALL_TEXTS}"
    )


def test_with_nothing_to_name_the_last_line_is_as_it_was() -> None:
    choice = choice_of("src/lem/cli.py")
    ran = all_green(choice)
    today = levels.landing_line(ran, choice, 0)
    nothing = levels.soft_named(BAND, levels.Diff("origin/main", ("src/lem/cli.py",)))
    assert levels.landing_line(ran, choice, 0, nothing) == today
    assert levels.landing_line(ran, choice, 0, None) == today
    assert today == (
        "total: collected 6, passed 6, skipped 0, failed 0; "
        f"ran {FAST_RAN}; not reached: journeys, browser; against origin/main"
    )


def test_the_landing_reads_the_texts_for_agents_in_the_folders_words_counts() -> None:
    assert levels.AGENT_TEXTS == words.FOLDERS
    assert levels.agent_text(NAP)
    assert levels.agent_text("agents/lem-builder.md")
    assert not levels.agent_text("skills/lem/assets/lem.css")
    assert not levels.agent_text("skills/lem-panel/SKILL.md")
    assert not levels.agent_text("docs/agents/page.md")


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


def imported(tree: ast.Module) -> set[str]:
    """The modules a file imports when it is imported, as pytest collects it: an import in a
    `TYPE_CHECKING` block or in a function's body does not run then, and is not read."""
    found: set[str] = set()
    todo: list[ast.AST] = list(tree.body)
    while todo:
        node = todo.pop()
        match node:
            case ast.FunctionDef() | ast.AsyncFunctionDef() | ast.Lambda():
                continue
            case ast.If(
                test=ast.Name(id="TYPE_CHECKING") | ast.Attribute(attr="TYPE_CHECKING")
            ):
                todo.extend(node.orelse)
            case ast.Import(names=names):
                found.update(alias.name for alias in names)
            case ast.ImportFrom(module=str() as module, level=0, names=names):
                found.add(module)
                found.update(f"{module}.{alias.name}" for alias in names)
            case _:
                todo.extend(ast.iter_child_nodes(node))
    return found


def module_file(tests: Path, module: str) -> Path | None:
    """The file of `module` on the tests' path (pyproject's `pythonpath`: src, then tests)."""
    for root in (tests.parent / "src", tests):
        base = root.joinpath(*module.split("."))
        for found in (base.with_name(f"{base.name}.py"), base / "__init__.py"):
            if found.is_file():
                return found
    return None


def reached(tests: Path, start: Path) -> set[Path]:
    """The files `start` reads when pytest collects it, followed through every module of the
    browser level's folder it imports, a case file too."""
    folder = tests / "browser"
    seen: set[Path] = set()
    todo = [start]
    while todo:
        tree = ast.parse(todo.pop().read_text(encoding="utf-8"))
        for module in imported(tree):
            found = module_file(tests, module)
            if found is None or found in seen:
                continue
            seen.add(found)
            if found.is_relative_to(folder):
                todo.append(found)
    return seen


def takes_board(tree: ast.Module) -> bool:
    """Whether a function of the file takes the fixture `board`: a parameter of that name, or
    `usefixtures("board")`."""
    for node in ast.walk(tree):
        match node:
            case ast.FunctionDef(args=args) | ast.AsyncFunctionDef(args=args):
                every = (*args.posonlyargs, *args.args, *args.kwonlyargs)
                if any(arg.arg == "board" for arg in every):
                    return True
            case ast.Call(func=ast.Attribute(attr="usefixtures"), args=given):
                if any(
                    isinstance(one, ast.Constant) and one.value == "board"
                    for one in given
                ):
                    return True
            case _:
                pass
    return False


def misplaced(tests: Path, site: levels.Site) -> list[str]:
    """Each case file of the browser level in the wrong part by what it reads at its collection,
    and each conftest.py that reads a file of one part only."""
    folder = tests / "browser"
    checkout = tests.parent

    def parts(start: Path) -> dict[str, str]:
        read = (
            found.relative_to(checkout).as_posix() for found in reached(tests, start)
        )
        return {path: part for path in read if (part := levels.part_of(path, site))}

    wrong = []
    for case in sorted(folder.glob("test*.py")):
        tree = ast.parse(case.read_text(encoding="utf-8"))
        its = levels.folder_part(case.name)
        other = levels.BOARD if its == levels.SITE else levels.SITE
        crossed = sorted(path for path, part in parts(case).items() if part == other)
        if crossed:
            wrong.append(f"{case.name} is a {its} case and reads {', '.join(crossed)}")
        if its == levels.SITE and takes_board(tree):
            wrong.append(f"{case.name} is a site case and takes the fixture board")
    for conftest in sorted(folder.rglob("conftest.py")):
        one_part = sorted(
            path for path, part in parts(conftest).items() if part != levels.BOTH
        )
        if one_part:
            wrong.append(f"{conftest.name} reads {', '.join(one_part)}")
    return wrong


def test_each_browser_case_file_is_in_the_part_of_what_it_reads_at_its_collection() -> (
    None
):
    assert misplaced(TESTS, SITE) == []
    # The four site case files import conftest.py for its types only, which the walk does
    # not follow: conftest.py imports the board's server in the fixture board only.
    for name in SITE_CASE_FILES:
        assert "browser.conftest" in ast.dump(
            ast.parse((TESTS / "browser" / name).read_text())
        )


def test_a_case_file_in_the_wrong_part_or_a_conftest_that_reads_one_part_fails(
    tmp_path: Path,
) -> None:
    tests = tmp_path / "tests"
    (tests / "browser").mkdir(parents=True)
    (tests / "unit" / "guides").mkdir(parents=True)
    (tmp_path / "src" / "lem" / "board").mkdir(parents=True)
    files = {
        "src/lem/board/__init__.py": "",
        "src/lem/board/app.py": "",
        "tests/unit/guides/built.py": "",
        "tests/browser/server.py": "from lem.board import app\n",
        "tests/browser/site_server.py": "",
        "tests/browser/board_ui.py": "",
        # The board's server at the top of conftest is read by both parts at their collection.
        "tests/browser/conftest.py": "import pytest\nfrom browser.server import serve\n",
        # A site case, by what it reads, under a board case's name: through another case file.
        "tests/browser/test_homepage.py": "from browser.test_site_opening import homepage\n",
        "tests/browser/test_site_opening.py": (
            "from typing import TYPE_CHECKING\n"
            "from unit.guides import built\n"
            "if TYPE_CHECKING:\n"
            "    from browser.server import Board\n"
            "def homepage():\n"
            "    from browser.server import serve\n"
        ),
        # Site cases that read the board: by a helper of the folder, or by the fixture board.
        "tests/browser/test_site_board.py": "from browser import server\n",
        "tests/browser/test_site_fixture.py": "def test_page(board):\n    pass\n",
        "tests/browser/test_site_marked.py": (
            "import pytest\n\n"
            '@pytest.mark.usefixtures("board")\n'
            "def test_page():\n    pass\n"
        ),
        "tests/browser/test_keys.py": "from browser import board_ui, server\n",
    }
    for path, text in files.items():
        (tmp_path / path).write_text(text)
    assert misplaced(tests, levels.Site()) == [
        (
            "test_homepage.py is a board case and reads tests/browser/test_site_opening.py, "
            "tests/unit/guides/built.py"
        ),
        (
            "test_site_board.py is a site case and reads src/lem/board/__init__.py, "
            "src/lem/board/app.py"
        ),
        "test_site_fixture.py is a site case and takes the fixture board",
        "test_site_marked.py is a site case and takes the fixture board",
        "conftest.py reads src/lem/board/__init__.py, src/lem/board/app.py",
    ]


def test_every_link_of_the_site_into_the_boards_folders_is_ground_of_both() -> None:
    checkout = TESTS.parent
    links = [
        link
        for folder in ("docs", "landing", "overrides")
        for link in (checkout / folder).rglob("*")
        if link.is_symlink()
    ]
    targets = {link.resolve().relative_to(checkout).as_posix() for link in links}
    assert "assets/lem.svg" in targets
    into_board = {
        path for path in targets if levels.touching((path,), levels.BOARD_GROUND)
    }
    assert into_board <= set(levels.BOTH_GROUND), into_board - set(levels.BOTH_GROUND)
