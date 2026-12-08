"""What a landing runs for a task's diff, and the last line that says what ran: the six fast
levels always, then the task's own case files of journeys and browser, those its diff changes or
adds, and no whole slow level, which the full level runs each night and before a release, and
never the release level, which neither a landing nor a full run runs; each
level's counts, and after a stop at a failed level each failed case, each level with no result and
each level that did not run; the note at the line's end of each changed text for agents over its
soft word limit, and of the sum over the total; and the diff as git gives it against `origin/BASE`
of the main checkout's settings."""

import tomllib
from pathlib import Path

import pytest

import levels
import words
from fakes.repo import run_git

TESTS = Path(__file__).resolve().parents[2]
ROOT = TESTS.parent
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
AT_NIGHT = "journeys and browser run each night and before a release"


def choice_of(*paths: str) -> levels.Choice:
    """What a landing runs for a diff against origin/main that changes `paths`, in this
    checkout."""
    return levels.chosen(levels.Diff("origin/main", paths), ROOT)


def green(*names: str) -> list[levels.Ended]:
    """Each of the levels `names` ended with one case, which passed."""
    return [levels.Ended(name, 0, PASSED) for name in names]


def all_green(choice: levels.Choice) -> list[levels.Ended]:
    """Every level of `choice` ended with one case, which passed: a run that did not stop."""
    return green(*choice.names)


# The case of criterion 7: the app and a fixture change, and no case file of a slow level.
CARDS = ("src/lem/board/views/cards.py", "tests/fixtures/board.py")


def test_a_diff_that_changes_no_slow_case_file_runs_the_six_fast_levels_only() -> None:
    choice = choice_of(*CARDS)
    assert choice.names == (
        "gates",
        "unit",
        "model",
        "histories",
        "contract",
        "hooks",
    )
    assert choice.files == ()


@pytest.mark.parametrize(
    "path",
    [
        # The test entry, its fakes and its fixtures, which every level's cases take.
        "tests/levels.py",
        "tests/__main__.py",
        "tests/conftest.py",
        "tests/fakes/repo.py",
        "tests/fixtures/board/moments.py",
        # What the browser cases open: a page of the site, the board, what both read.
        "docs/board.md",
        "landing/index.html",
        "skills/lem/assets/board.css",
        "src/lem/board/pages/render.py",
        "uv.lock",
        # A helper of a slow level's folder, which is no case file.
        "tests/browser/conftest.py",
        "tests/browser/board_ui.py",
        "tests/journeys/conftest.py",
        "tests/journeys/agent.py",
        # A folder whose name only starts as a slow level's does.
        "tests/journeys_old/test_x.py",
    ],
)
def test_no_change_but_a_slow_case_file_brings_a_slow_case_into_a_landing(
    path: str,
) -> None:
    assert choice_of(path, *CARDS) == choice_of(*CARDS)


def test_a_changed_case_file_of_a_slow_level_runs_that_file_and_no_other_of_it() -> (
    None
):
    # Step 3 of criterion 7: the branch changes one browser case file.
    choice = choice_of("tests/browser/test_close_refresh.py", *CARDS)
    assert choice.names == (*levels.FAST, "browser")
    assert choice.files == (("browser", ("tests/browser/test_close_refresh.py",)),)
    both = choice_of(
        "tests/journeys/test_night.py",
        "tests/browser/test_close_refresh.py",
        "tests/journeys/landing/test_merge.py",
    )
    assert both.names == (*levels.FAST, "journeys", "browser")
    assert both.files == (
        (
            "journeys",
            ("tests/journeys/landing/test_merge.py", "tests/journeys/test_night.py"),
        ),
        ("browser", ("tests/browser/test_close_refresh.py",)),
    )


def test_a_case_file_is_one_pytest_collects_and_the_checkout_holds(
    tmp_path: Path,
) -> None:
    for path in (
        "tests/journeys/landing/test_added.py",
        "tests/browser/testkeys.py",
        "tests/browser/helper.py",
    ):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text("")
    diff = levels.Diff(
        "origin/main",
        (
            "tests/browser/helper.py",
            "tests/browser/testkeys.py",
            # A case file the task removed is not there to run.
            "tests/journeys/test_removed.py",
            "tests/journeys/landing/test_added.py",
        ),
    )
    assert levels.chosen(diff, tmp_path).files == (
        ("journeys", ("tests/journeys/landing/test_added.py",)),
        ("browser", ("tests/browser/testkeys.py",)),
    )


def test_the_case_files_of_a_slow_level_are_those_pytest_collects() -> None:
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    pytest_options = pyproject["tool"]["pytest"]["ini_options"]
    assert pytest_options["python_files"] == [levels.CASE_FILES]


def test_the_release_level_runs_alone_and_neither_a_full_run_nor_a_landing_runs_it() -> (
    None
):
    # Criterion 2: the version comparison runs only in step 2 of "A release", after the version
    # changes, so neither the full run of step 1 nor a task's landing holds it.
    folder = str(TESTS / "release")
    assert "release" in levels.LEVELS
    assert levels.selection(TESTS, "release", []) == [folder]
    assert "release" not in [name for name, _ in levels.full_levels(TESTS)]
    for level in ("full", "landing"):
        assert folder not in levels.selection(TESTS, level, [])
    assert "release" not in choice_of("tests/release/test_version.py", *CARDS).names
    unread = levels.chosen(levels.Diff(why="it could not read the base"), ROOT)
    assert "release" not in unread.names


def test_the_last_line_names_the_levels_that_ran_and_that_journeys_and_browser_run_at_night() -> (
    None
):
    # Step 4 of criterion 7.
    choice = choice_of(*CARDS)
    assert levels.landing_line(all_green(choice), choice, 0) == (
        "total: collected 6, passed 6, skipped 0, failed 0; "
        f"ran {FAST_RAN}; {AT_NIGHT}; against origin/main"
    )
    assert levels.AT_NIGHT == AT_NIGHT


def test_the_last_line_names_the_case_files_of_each_slow_level_that_ran() -> None:
    choice = choice_of(
        "tests/journeys/test_night.py",
        "tests/journeys/landing/test_merge.py",
        "tests/browser/test_close_refresh.py",
    )
    assert levels.landing_line(all_green(choice), choice, 0) == (
        "total: collected 8, passed 8, skipped 0, failed 0; "
        f"ran {FAST_RAN}, journeys (tests/journeys/landing/test_merge.py, "
        f"tests/journeys/test_night.py: {ONE}), "
        f"browser (tests/browser/test_close_refresh.py: {ONE}); "
        f"{AT_NIGHT}; against origin/main"
    )
    # A wait for the browser lock is named when it was one.
    ran = all_green(choice)
    assert levels.landing_line(ran, choice, 0.4).endswith("; against origin/main")
    assert levels.landing_line(ran, choice, 75.4).endswith(
        "; against origin/main; waited 75 s for the browser lock"
    )


# The case of criterion 1, with the four failed cases of a unit level, as their result lines
# name them.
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
UNIT_STOP = (
    "total: collected 7, passed 3, skipped 0, failed 4 (unit 4); "
    f"ran gates ({ONE}), unit (collected 6, passed 2, skipped 0, failed 4); "
    f"failed: {', '.join(FOUR_FAILED)}; "
)


def test_a_landing_that_stops_at_unit_names_each_failed_case_and_each_level_after_it() -> (
    None
):
    # The case of criterion 1: the branch changes the case file tests/journeys/landing/
    # test_merge.py and breaks the unit level, and the run stops there.
    choice = choice_of("tests/journeys/landing/test_merge.py")
    ran = [*green("gates"), UNIT_FAILED]
    assert levels.landing_line(ran, choice, 0) == (
        f"{UNIT_STOP}did not run: model, histories, contract, hooks, "
        "journeys (tests/journeys/landing/test_merge.py); "
        f"{AT_NIGHT}; against origin/main"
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


def test_a_level_with_no_result_stops_the_run_and_the_levels_after_it_do_not_run() -> (
    None
):
    choice = choice_of(
        "tests/journeys/test_night.py", "tests/browser/test_close_refresh.py"
    )
    gone = levels.Ended("journeys", 1, why="no completed mark")
    assert gone.failed
    assert levels.landing_line([*green(*levels.FAST), gone], choice, 0) == (
        "total: collected 6, passed 6, skipped 0, failed 0, no result 1 (journeys); "
        f"ran {FAST_RAN}; no result: journeys (no completed mark); "
        "did not run: browser (tests/browser/test_close_refresh.py); "
        f"{AT_NIGHT}; against origin/main"
    )
    # A fast level with no folder names that as its why.
    lost = levels.Ended("model", 1, why="no folder")
    assert levels.landing_line([*green("gates", "unit"), lost], choice, 0) == (
        "total: collected 2, passed 2, skipped 0, failed 0, no result 1 (model); "
        f"ran gates ({ONE}), unit ({ONE}); no result: model (no folder); "
        "did not run: histories, contract, hooks, journeys (tests/journeys/test_night.py), "
        "browser (tests/browser/test_close_refresh.py); "
        f"{AT_NIGHT}; against origin/main"
    )


def test_a_diff_the_landing_cannot_read_runs_the_fast_levels_and_says_what_repairs_it() -> (
    None
):
    why = (
        "it could not read the base origin/main (git merge-base: fatal: Not a valid "
        "object name origin/main), and git fetch origin repairs that"
    )
    choice = levels.chosen(levels.Diff("origin/main", None, why), ROOT)
    assert choice.names == levels.FAST
    unread = f"no journey or browser case file of the task ran: {why}"
    assert levels.landing_line(all_green(choice), choice, 0) == (
        f"total: collected 6, passed 6, skipped 0, failed 0; ran {FAST_RAN}; "
        f"{AT_NIGHT}; {unread}"
    )
    # A stop says the same after the levels that did not run.
    assert levels.landing_line([*green("gates"), UNIT_FAILED], choice, 0) == (
        f"{UNIT_STOP}did not run: model, histories, contract, hooks; {AT_NIGHT}; {unread}"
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
        f"ran {FAST_RAN}; {AT_NIGHT}; against origin/main; "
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
        f"ran {FAST_RAN}; {AT_NIGHT}; against origin/main"
    )


def test_the_landing_reads_the_texts_for_agents_in_the_folders_words_counts() -> None:
    assert levels.AGENT_TEXTS == words.FOLDERS
    assert levels.agent_text(NAP)
    assert levels.agent_text("agents/lem-builder.md")
    assert not levels.agent_text("skills/lem/assets/lem.css")
    assert not levels.agent_text("skills/lem-panel/SKILL.md")
    assert not levels.agent_text("docs/agents/page.md")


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
