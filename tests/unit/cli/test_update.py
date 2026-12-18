"""`lem update` and the plan of its steps (`docs/plans/2026-12-13-board-offers-the-new-release-
with-its-changelog.md`, criteria 4, 5, 6, 8, 11 and 12): the order of the steps and the installs
they take, the stop at a failed step, the installs the update leaves, one update at a time, the
commands by hand for an app that is no Homebrew keg, and the owner's yes in a terminal.

The rule of the plan is a call of its function with the facts of a Mac. A run of the steps, the
facts read from Claude Code's and Codex's lists, and the command itself run on a stand-in Mac in
the case's folder (`update_mac.py`): stand-in `brew`, `claude` and `codex` on a search path of
their own, a Claude Code profile and a keg of Lem there. No real install command runs, and a
stand-in transport answers for GitHub.
"""

import json
import os
from dataclasses import dataclass
from typing import TYPE_CHECKING

import httpx
import msgspec
import pytest
from click.testing import CliRunner
from msgspec.structs import replace

from fakes.records import MOMENT
from lem.adapters import github_releases
from lem.app.update import installs, record
from lem.app.update.offer import Offer
from lem.app.update.runner import Runner, env_of
from lem.board.views.frame import update as update_view
from lem.cli.update import attempt, command
from lem.kernel import folders, locks
from lem.model.update.facts import App, Claude, Codex
from lem.model.update.news import news
from lem.model.update.plan import digest, plan_of
from unit.cli.update_mac import (
    OLD,
    RELEASES,
    TARGET,
    Stand,
    codex_list,
    codex_markets,
    lines_of,
    mac_of,
)

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.update.facts import Mac

BREW = "brew upgrade pySilver/tap/lem"
MARKET = "claude plugin marketplace update lem"
FOR_USER = "claude plugin update lem@lem --scope user"
PROJECT = "claude plugin update lem@lem --scope project"
CODEX_STEPS = [
    "codex plugin marketplace remove lem",
    f"codex plugin marketplace add pySilver/lem --ref v{TARGET}",
    "codex plugin add lem@lem",
]
USER = Claude(scope="user", folder="/Users/owner", there=True, version=OLD)
SHOP = Claude(scope="project", folder="/Users/owner/shop", there=True, version=OLD)
BLOG = Claude(scope="project", folder="/Users/owner/blog", there=True, version=OLD)
IN_SHOP = f"cd /Users/owner/shop && {PROJECT}"
IN_BLOG = f"cd /Users/owner/blog && {PROJECT}"
CODEX = Codex(listed=True, version=OLD, market=True)
# A fork of Lem: its marketplace's GitHub repository, as Codex lists a Git marketplace.
FORK = "https://github.com/acme/lem.git"
HOLDER = "20261214T090000Z-abcdef"
# What each step's environment holds of the two variables the update sets or takes out:
# `HOMEBREW_NO_INSTALL_CLEANUP`, and whether `CLAUDECODE` is still there.
ENVIRONS = {"brew": ("1", True), "claude": (None, False), "codex": (None, True)}


@pytest.mark.parametrize(
    ("mac", "lines"),
    [
        pytest.param(
            mac_of(OLD, (SHOP, USER, BLOG), CODEX),
            [BREW, MARKET, FOR_USER, IN_SHOP, IN_BLOG, *CODEX_STEPS],
            id="each-install-behind",
        ),
        pytest.param(
            mac_of(OLD, (SHOP, USER, BLOG)),
            [BREW, MARKET, FOR_USER, IN_SHOP, IN_BLOG],
            id="no-lem-in-codex",
        ),
        pytest.param(
            mac_of(OLD, (SHOP, USER, replace(BLOG, version=TARGET)), CODEX),
            [BREW, MARKET, FOR_USER, IN_SHOP, *CODEX_STEPS],
            id="blog-at-the-target",
        ),
    ],
)
def test_the_steps_come_in_one_order_one_for_each_install_behind(
    mac: Mac, lines: list[str]
) -> None:
    """Criterion 4: the app's brew step, the marketplace's update, the user's plugin, then each
    project's in the order of Claude Code's list in its own folder, then Codex's three steps at
    the tag; an install this Mac does not have, or one at the target, has no step. The brew step
    keeps the old keg that a running task reads from, and no `claude` step gets `CLAUDECODE`."""
    plan = plan_of(mac, TARGET)
    assert lines_of(plan.steps) == lines
    environ = {"PATH": "/usr/bin", "CLAUDECODE": "1"}
    found = [env_of(step, environ) for step in plan.steps]
    held = [
        (one.get("HOMEBREW_NO_INSTALL_CLEANUP"), "CLAUDECODE" in one) for one in found
    ]
    assert held == [ENVIRONS[step.argv[0]] for step in plan.steps]


def test_a_failed_step_stops_the_update_and_the_installs_behind_keep_the_notice(
    tmp_path: Path,
) -> None:
    """Criterion 5: with the app already at the target, `claude plugin update lem@lem --scope
    user` exits 1 with "Plugin not found": that step is failed with those words, the steps
    after it are not run and no command of theirs runs, and the record says the same. Lem's
    plugin is still behind, so the notice stays and the next plan runs only the steps of the
    installs still behind, with no brew step."""
    stand = Stand(tmp_path)
    stand.marketplace(f"v{TARGET}")
    stand.answer(FOR_USER, exit=1, print="Plugin not found\n")
    user = replace(USER, folder=str(stand.home))
    shop = replace(SHOP, folder=str(stand.project("shop")))
    mac = mac_of(TARGET, (user, shop), CODEX)
    plan = plan_of(mac, TARGET)
    runner = Runner(
        home=stand.lem,
        environ=stand.environ,
        package=stand.keg(TARGET),
        say=lambda _line: None,
    )
    started = record.Run(attempt=HOLDER, started=MOMENT, target=TARGET)
    run = runner.ran(started, plan)
    states = [(one.command, one.state) for one in run.steps]
    rest = [(line, "not run") for line in (PROJECT, *CODEX_STEPS)]
    assert states == [(MARKET, "done"), (FOR_USER, "failed"), *rest]
    assert "Plugin not found" in run.steps[1].said
    assert stand.lines() == [MARKET, FOR_USER]
    assert record.read(stand.lem) == run
    told = news(RELEASES, installs.installs_of(mac))
    assert told is not None
    assert (told.newest.number, BREW in lines_of(plan.steps)) == (TARGET, False)


def test_the_update_takes_only_lems_own_installs_and_names_each_other(
    tmp_path: Path,
) -> None:
    """Criterion 6: of Claude Code's list, the user's install and a project's whose folder is
    there and whose marketplace is Lem's own GitHub repository get steps; a project that
    declares a fork's marketplace is left with the command that updates it by hand, a project
    whose folder is gone is left with no command, and Lem in Codex from a fork's marketplace is
    left with its command by hand."""
    stand = Stand(tmp_path, programs=("brew", "claude", "codex"))
    stand.marketplace(f"v{TARGET}")
    shop = stand.project("shop")
    fork = stand.project("fork")
    gone = tmp_path / "gone"
    (fork / ".claude").mkdir()
    declared = {"lem": {"source": {"source": "github", "repo": "acme/lem"}}}
    (fork / ".claude" / "settings.json").write_text(
        json.dumps({"extraKnownMarketplaces": declared}), "utf-8"
    )
    stand.listed(
        ("user", None, OLD),
        ("project", shop, OLD),
        ("project", fork, OLD),
        ("project", gone, OLD),
    )
    stand.answer("codex plugin list --json -m lem", print=codex_list(OLD, FORK))
    stand.answer("codex plugin marketplace list --json", print=codex_markets(FORK))
    found = installs.gathered(stand.environ, stand.keg(OLD))
    plan = plan_of(found.mac, TARGET)
    assert found.unread == ()
    assert lines_of(plan.steps) == [BREW, MARKET, FOR_USER, f"cd {shop} && {PROJECT}"]
    left = [(one.name, one.command is not None) for one in plan.left]
    assert left == [
        (f"lem@lem in {fork}", True),
        (f"lem@lem in {gone}", False),
        ("Lem in Codex", True),
    ]


def test_a_second_start_while_an_update_runs_starts_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Criterion 8: while a run holds the update's lock, `lem update --yes` names that run's
    attempt on its first line, refuses `update-runs` with that run's record as its result, and
    writes no record of its own."""
    home = folders.home_for_writing(os.environ)
    running = record.Run(
        attempt=HOLDER,
        started=MOMENT,
        target=TARGET,
        steps=(record.Ran(command=BREW, name="Lem's app", state="runs"),),
    )
    record.written(home, running)
    before = (home / record.RECORD).read_bytes()
    with locks.tried(home / record.LOCK) as stream:
        assert stream is not None
        stream.write(HOLDER)
        stream.flush()
        found = command.run(command.Call(unasked=True))
    refused = None if found.refusal is None else found.refusal.code
    assert (found.ok, refused) == (False, "update-runs")
    assert capsys.readouterr().err.splitlines()[0] == f"attempt: {HOLDER}"
    assert found.outcome is not None
    assert msgspec.json.decode(found.outcome)["attempt"] == HOLDER
    assert (home / record.RECORD).read_bytes() == before


def test_an_app_that_is_no_keg_gets_the_commands_by_hand_and_no_confirm() -> None:
    """Criterion 11: with Lem's app not installed with Homebrew, the plan runs no step and gives
    the commands for the owner to run by hand, the app's documented install first; the overlay
    shows them, the notes of the newer release, and no confirm."""
    mac = mac_of(OLD, (USER,), keg=False)
    plan = plan_of(mac, TARGET)
    hand = ["brew install pySilver/tap/lem", MARKET, FOR_USER]
    assert (plan.steps, [one.command for one in plan.hand]) == ((), hand)
    told = news(RELEASES, installs.installs_of(mac))
    assert told is not None
    body = update_view.offered(Offer(news=told, plan=plan, digest=digest(plan)))
    assert (body.confirm, body.target, body.plan) == (None, None, None)
    assert [one.command for one in body.hand] == hand
    assert [one.tag for one in body.notes] == [f"v{TARGET}"]


@dataclass(frozen=True, kw_only=True)
class Typed:
    """One `lem update` in a terminal: whether one is there, what the owner answers, the status
    of GitHub's answer, and the releases of Lem's app and of the user's install of its
    plugin."""

    terminal: bool = True
    answer: str = "y\n"
    status: int = 200
    app: str = TARGET
    user: str = OLD


def github(status: int) -> httpx.MockTransport:
    """A stand-in for GitHub's list of Lem's releases, which answers with `status`."""
    listed = [
        {"tag_name": one.tag, "name": one.title, "body": one.body} for one in RELEASES
    ]
    return httpx.MockTransport(lambda _request: httpx.Response(status, json=listed))


# The notes of each release and the commands of the steps, as `lem update` may print them.
PRINTABLE = frozenset({*(one.body for one in RELEASES), BREW, MARKET, FOR_USER})
QUESTION = f"Update Lem to {TARGET}?"


def asked_of(output: str) -> tuple[list[str], list[str]]:
    """What `lem update` printed before the owner's yes, of the notes and the commands, and
    the line of each step that ended after it."""
    said = output.splitlines()
    question = next(
        (index for index, line in enumerate(said) if line.startswith(QUESTION)),
        len(said),
    )
    before = [line.strip() for line in said[:question]]
    ended = [line for line in said[question:] if line.startswith(("done:", "failed:"))]
    return [line for line in before if line in PRINTABLE], ended


@pytest.mark.parametrize(
    ("typed", "code", "shown", "lines"),
    [
        pytest.param(
            Typed(terminal=False), "update-unattended", [], [], id="no-terminal"
        ),
        pytest.param(
            Typed(answer="n\n"), "update-no", [MARKET, FOR_USER], [], id="his-no"
        ),
        pytest.param(
            Typed(), None, [MARKET, FOR_USER], [MARKET, FOR_USER], id="his-yes"
        ),
        pytest.param(
            Typed(app=OLD),
            None,
            [RELEASES[0].body, BREW, MARKET, FOR_USER],
            [BREW, MARKET, FOR_USER],
            id="his-yes-with-the-app-behind",
        ),
        pytest.param(Typed(user=TARGET), None, [], [], id="each-at-the-newest"),
        pytest.param(
            Typed(status=503), "update-unanswered", [], [], id="github-silent"
        ),
    ],
)
def test_lem_update_in_a_terminal_runs_its_steps_only_after_his_yes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    typed: Typed,
    code: str | None,
    shown: list[str],
    lines: list[str],
) -> None:
    """Criterion 12: `lem update` asks GitHub at its start, and with no answer refuses; with no
    one at the terminal and no `--yes` it refuses; before the owner's yes it prints the notes
    of each release newer than the app and the commands of the steps in their order; it runs
    no step on his no, and with each install at the newest release, where it says that
    nothing ran; after his yes it runs the steps of the installs behind, in their order, and
    says each as it ends. The app is a keg, at the newest release unless the case says
    otherwise, which `brew upgrade` brings there, and the run from a clone of Lem's source is
    let through: those are the facts of criteria 4 and 10."""
    stand = Stand(tmp_path)
    for name, setting in stand.environ.items():
        monkeypatch.setenv(name, setting)
    stand.marketplace(f"v{TARGET}")
    stand.listed(("user", None, typed.user))
    stand.answer(
        FOR_USER, writes={str(stand.installs): stand.list_of(("user", None, TARGET))}
    )
    app = App(version=typed.app, keg=True, command=str(stand.bin / "lem"))
    monkeypatch.setattr(installs, "app_of", lambda _package: app)
    monkeypatch.setattr(installs, "app_now", lambda _package: TARGET)
    monkeypatch.setattr(attempt, "refused_here", lambda _home: None)
    asked = github_releases.listed
    transport = github(typed.status)
    monkeypatch.setattr(
        github_releases,
        "listed",
        lambda oldest, _transport=None: asked(oldest, transport),
    )
    monkeypatch.setattr(os, "isatty", lambda _fd: typed.terminal)
    ran = CliRunner().invoke(
        command.COMMAND, [], input=typed.answer, standalone_mode=False
    )
    refused = getattr(ran.exception, "code", None)
    assert (refused, stand.lines()) == (code, lines), ran.output
    done = [f"done: {line}" for line in lines]
    assert asked_of(ran.output) == (shown, done), ran.output
    if code is None:
        assert ran.return_value.ok is True
        assert ran.return_value.say.endswith("nothing ran.") is not bool(lines)
