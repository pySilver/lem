"""`lem settings set`: one line written into the local, home or machine file, checked before
the file changes, every other line and comment kept, and the value then in force with its
`from`; nothing writes the team's file."""

import threading
from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.repo import RealRepo, run_git
from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.settings import edit, reading
from lem.settings.places import LOCAL, Scope
from lem.settings.write import Asked, set_setting
from unit.settings.given import Given, given, slug

if TYPE_CHECKING:
    from pathlib import Path

    from lem.settings.answer import Set

HOME = "~/config/lem/settings.toml"


def set_in(setup: Given, key: str, word: str, scope: Scope) -> Set:
    """`lem settings set KEY WORD --SCOPE` in the checkout of `setup`."""
    asked = Asked(
        key=key, word=word, scope=scope, folder=setup.checkout, environ=setup.environ
    )
    return set_setting(asked)


def test_set_local_writes_a_whole_seat_and_says_where_it_comes_from(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path, team="[seats]\nreviewer = 'claude/opus:high'\n")
    said = set_in(setup, "seats.reviewer", "codex/gpt-6.2-sol:high", Scope.local)
    assert said.line == 'reviewer = "codex/gpt-6.2-sol:high"'
    assert said.in_force == "codex/gpt-6.2-sol:high"
    assert said.source == ".lem/settings.local.toml"
    assert 'reviewer = "codex/gpt-6.2-sol:high"' in (setup.checkout / LOCAL).read_text()


@pytest.mark.parametrize(
    ("key", "word", "said"),
    [
        ("seats.reviewer", "codex/gpt:high:low", "holds 2 `:`"),
        ("seats.reviewer", "codex", "names no model and no effort"),
        ("seats.reviewer", "gemini/pro:high", "names the agent 'gemini'"),
        ("seats.reviewer", "false", "Expected `str`"),
        ("seats.planner", "codex/gpt-6.2-sol:high", "must be claude"),
        ("seats.experts", "claude/a:b,codex/c:d,claude/e:f", "length <= 2"),
        ("seats.reviwer", "codex/a:b", "did you mean reviewer?"),
        ("seats", "codex/a:b", "names no setting"),
    ],
    ids=slug,
)
def test_set_refuses_a_value_its_key_does_not_take_and_writes_nothing(
    tmp_path: Path, key: str, word: str, said: str
) -> None:
    setup = given(tmp_path, local="# the owner's own note\n[seats]\nmerger = 'codex'\n")
    before = (setup.checkout / LOCAL).read_text()
    with pytest.raises(Refusal) as caught:
        set_in(setup, key, word, Scope.local)
    assert said in f"{caught.value.why} {caught.value.fix}"
    assert (setup.checkout / LOCAL).read_text() == before


def test_default_takes_the_line_out_and_keeps_every_other_line_as_written(
    tmp_path: Path,
) -> None:
    text = (
        "# the owner's own note\n[seats]\n# who reviews here\n"
        "reviewer = 'codex/a:high'  # for a while\nmerger   =   'codex'\n"
    )
    setup = given(tmp_path, team="[seats]\nreviewer = 'claude/opus:high'\n", local=text)
    said = set_in(setup, "seats.reviewer", "default", Scope.local)
    assert said.line is None
    assert said.source == ".lem/settings.toml"
    assert said.said.endswith(".lem/settings.local.toml names none")
    assert (setup.checkout / LOCAL).read_text() == (
        "# the owner's own note\n[seats]\n# who reviews here\nmerger   =   'codex'\n"
    )


@pytest.mark.parametrize(
    ("key", "word", "scope", "fix"),
    [
        ("checks.commands", "make", Scope.local, "edit .lem/settings.toml by hand"),
        (
            "built.dist/app.js",
            "npm run build",
            Scope.local,
            "edit .lem/settings.toml by hand",
        ),
        ("built.Makefile", "make", Scope.home, "edit .lem/settings.toml by hand"),
        ("corrections.collect", "yes", Scope.local, "--machine"),
        ("seats.reviewer", "codex/a:b", Scope.machine, "--home or --local"),
        ("state.keep_days", "3", Scope.home, "--local"),
        ("ask.style", "bold", Scope.local, "--home"),
    ],
    ids=slug,
)
def test_a_table_its_file_may_not_hold_is_refused_with_the_file_that_may(
    tmp_path: Path, key: str, word: str, scope: Scope, fix: str
) -> None:
    with pytest.raises(Refusal) as caught:
        set_in(given(tmp_path), key, word, scope)
    assert caught.value.code == "table-place"
    assert fix in caught.value.fix


def test_a_wrong_value_already_in_the_file_is_refused_and_the_file_stays(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path, machine="# mine\n[corrections]\ncollect = 'yes'\n")
    with pytest.raises(Refusal, match=r"corrections\.collect"):
        set_in(setup, "load.start", "9", Scope.machine)
    assert (
        setup.home / "machine.toml"
    ).read_text() == "# mine\n[corrections]\ncollect = 'yes'\n"


def test_set_local_from_a_tasks_worktree_writes_the_main_checkouts_file(
    tmp_path: Path,
) -> None:
    team = b"[branch]\nbase = 'main'\n"
    repo = RealRepo.init(tmp_path / "repo", {".lem/settings.toml": team})
    worktree = repo.checkout / ".lem" / "worktrees" / "fix-it"
    run_git(repo.checkout, "worktree", "add", "--quiet", "-b", "fix-it", str(worktree))
    ran = lem(
        "settings",
        "set",
        "seats.reviewer",
        "codex/gpt-6.2-sol:high",
        "--local",
        cwd=worktree,
    )
    assert ran.code == 0, ran.stderr
    assert (repo.checkout / LOCAL).is_file()
    assert not (worktree / LOCAL).exists()
    shown = lem("settings", "show", cwd=worktree).result()
    assert isinstance(shown, dict)
    assert shown["settings"]["seats"]["reviewer"] == "codex/gpt-6.2-sol:high"
    assert shown["from"]["seats.reviewer"] == ".lem/settings.local.toml"
    assert shown["seats"]["reviewer"]["agent"] == "codex"


def test_a_reset_keeps_the_owners_comment_on_the_tables_header(tmp_path: Path) -> None:
    text = "[seats] # keep this note\nreviewer = 'codex/a:high'\n"
    setup = given(tmp_path, local=text)
    set_in(setup, "seats.reviewer", "default", Scope.local)
    assert "# keep this note" in (setup.checkout / LOCAL).read_text()


def test_a_second_writer_waits_for_the_lock_and_keeps_the_first_ones_line(
    tmp_path: Path,
) -> None:
    setup = given(tmp_path, machine="[load]\nstart = 9\n")
    where = reading.Where(checkout=None, home=setup.home, environ=setup.environ)
    lock = setup.home / "machine.lock"
    second = edit.Edit(
        scope=Scope.machine,
        path=setup.home / "machine.toml",
        lock=lock,
        table="handoff",
        key="tokens",
        given=200_000,
    )
    writer = threading.Thread(target=edit.applied, args=(second, where))
    with locks.held(lock):
        writer.start()
        writer.join(timeout=0.5)
        assert writer.is_alive()
        (setup.home / "machine.toml").write_text("[load]\nstart = 12\n")
    writer.join()
    assert (setup.home / "machine.toml").read_text() == (
        "[load]\nstart = 12\n\n[handoff]\ntokens = 200000\n"
    )
