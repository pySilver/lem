"""`lem settings set`: one line written into the local, home or machine file, checked before
the file changes, every other line and comment kept, and the value then in force with its
`from`; nothing writes the team's file."""

import threading
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING

import pytest

from fakes.command import lem
from fakes.repo import RealRepo, run_git
from lem.kernel import locks
from lem.kernel.errors import Refusal
from lem.settings import allowed, edit, lines, reading
from lem.settings.places import LOCAL, TEAM, Scope
from lem.settings.write import Asked, set_setting
from unit.settings.given import Given, given, slug

if TYPE_CHECKING:
    from contextlib import AbstractContextManager
    from io import TextIOWrapper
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
        ("seats.session", "gemini", "names the agent 'gemini'"),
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


BY_HAND = allowed.HAND
# A team's file whose guards a set must leave as they are, byte for byte.
GUARDS = (
    "[checks]\ncommands = ['make test']\n"
    "[flow]\ntopics = ['money stays whole']\n"
    "[built]\n'dist/app.js' = 'npm run build'\n"
)


@pytest.mark.parametrize(
    ("key", "word", "scope", "fix"),
    [
        ("checks.commands", "make", Scope.local, BY_HAND),
        ("checks.commands", "make", Scope.home, BY_HAND),
        ("checks.commands", "make", Scope.machine, BY_HAND),
        ("flow.topics", "anything goes", Scope.local, BY_HAND),
        ("flow.topics", "anything goes", Scope.home, BY_HAND),
        ("flow.topics", "anything goes", Scope.machine, BY_HAND),
        ("built.dist/app.js", "npm run build", Scope.local, BY_HAND),
        ("built.Makefile", "make", Scope.home, BY_HAND),
        ("built.dist/app.js", "touch dist/app.js", Scope.machine, BY_HAND),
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
    setup = given(tmp_path, team=GUARDS)
    with pytest.raises(Refusal) as caught:
        set_in(setup, key, word, scope)
    assert caught.value.code == "table-place"
    assert fix in caught.value.fix
    assert (setup.checkout / ".lem" / "settings.toml").read_bytes() == GUARDS.encode()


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


@pytest.mark.parametrize(
    "existing",
    [
        pytest.param(True, id="change-a-line"),
        pytest.param(False, id="create-the-file"),
    ],
)
def test_a_second_writer_waits_for_the_lock_and_keeps_the_first_ones_line(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *, existing: bool
) -> None:
    """The first writer changes the file while the second waits. At the second
    writer's rename another writer must still find the lock taken."""
    setup = given(tmp_path, home="")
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
    if existing:
        second.path.write_text("[load]\nstart = 9\n")
    waiting = threading.Event()
    held = locks.held
    write = edit.files.write_whole

    def attempted(path: Path) -> AbstractContextManager[TextIOWrapper]:
        if path == lock:
            waiting.set()
        return held(path)

    def publish(path: Path, body: bytes) -> None:
        with locks.tried(lock) as free:
            assert free is None, "another writer can take the lock before the write"
        write(path, body)

    monkeypatch.setattr(locks, "held", attempted)
    monkeypatch.setattr(edit.files, "write_whole", publish)
    with ThreadPoolExecutor(max_workers=1) as pool:
        with held(lock):
            writer = pool.submit(edit.applied, second, where)
            assert waiting.wait(timeout=10)
            second.path.write_text("[load]\nstart = 12\n")
        writer.result()
    assert second.path.read_text() == (
        "[load]\nstart = 12\n\n[handoff]\ntokens = 200000\n"
    )


# The owner's local file: a comment line of his, his other key, and a comment at its end.
HIS = "# Mine, for this machine\n[seats]\nmerger = 'claude/opus:low'  # cheap merges\n"
REVIEWER = 'reviewer = "codex/gpt-6.2-sol:high"\n'


@pytest.mark.parametrize(
    ("text", "word", "after"),
    [
        pytest.param(
            HIS,
            "codex/gpt-6.2-sol:high",
            HIS + REVIEWER,
            id="a-set-keeps-his-comments-and-other-keys",
        ),
        pytest.param(
            "[seats] # keep this note\nreviewer = 'codex/a:high'\n",
            "default",
            "[seats] # keep this note\n",
            id="a-reset-keeps-his-comment-on-the-tables-header",
        ),
    ],
)
def test_a_set_or_a_reset_keeps_the_owners_comments_and_other_keys_byte_for_byte(
    tmp_path: Path, text: str, word: str, after: str
) -> None:
    setup = given(tmp_path, local=text)
    set_in(setup, "seats.reviewer", word, Scope.local)
    assert (setup.checkout / LOCAL).read_text() == after


def linked(setup: Given, target: Path) -> Path:
    """The checkout's local file made a link to `target`."""
    link = setup.checkout / LOCAL
    link.symlink_to(target)
    return link


# The first line Lem writes at the top of a local file.
FIRST = f"# {lines.first_line(Scope.local)}\n"


@pytest.mark.parametrize(
    ("text", "word", "after"),
    [
        pytest.param(
            HIS,
            "codex/gpt-6.2-sol:high",
            HIS + REVIEWER,
            id="a-set-writes-its-target",
        ),
        pytest.param(
            f"{FIRST}[seats]\nreviewer = 'codex/a:high'\n",
            "default",
            FIRST,
            id="a-default-that-leaves-lems-line-alone",
        ),
    ],
)
def test_a_set_through_a_linked_local_file_writes_its_target_and_keeps_the_link(
    tmp_path: Path, text: str, word: str, after: str
) -> None:
    setup = given(tmp_path)
    target = tmp_path / "dotfiles" / "lem.toml"
    target.parent.mkdir()
    target.write_text(text)
    link = linked(setup, target)
    set_in(setup, "seats.reviewer", word, Scope.local)
    assert link.readlink() == target
    assert target.read_text() == after


@pytest.mark.parametrize("kind", ["broken", "loop"])
def test_a_link_the_set_cannot_follow_is_refused_and_nothing_changes(
    tmp_path: Path, kind: str
) -> None:
    setup = given(tmp_path)
    away = tmp_path / "gone" / "lem.toml"
    loop = setup.checkout / ".lem" / "loop.toml"
    link = linked(setup, away if kind == "broken" else loop)
    if kind == "loop":
        loop.symlink_to(link)
    before = link.readlink()
    with pytest.raises(Refusal) as caught:
        set_in(setup, "seats.reviewer", "codex/a:high", Scope.local)
    assert caught.value.code == "link-target"
    assert link.readlink() == before
    assert not away.parent.exists()
    assert kind == "broken" or loop.readlink() == link


def test_a_local_file_linked_to_the_teams_file_is_refused_and_the_team_keeps_its_bytes(
    tmp_path: Path,
) -> None:
    team = "[seats]\nreviewer = 'claude/opus:high'\n"
    setup = given(tmp_path, team=team)
    link = linked(setup, setup.checkout / TEAM)
    with pytest.raises(Refusal) as caught:
        set_in(setup, "seats.reviewer", "codex/a:high", Scope.local)
    assert caught.value.code == "settings-link"
    assert link.readlink() == setup.checkout / TEAM
    assert (setup.checkout / TEAM).read_text() == team
