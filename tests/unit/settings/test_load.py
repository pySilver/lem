"""The four files read and checked: each table in its place, each key known, each value of its
form, and every value in force from the nearest file that holds it, with its `from`."""

from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.repo import RealRepo, run_git
from lem.kernel.errors import Refusal
from lem.settings import described, landing, load
from lem.settings.personal import OWN_LAND
from lem.settings.team import Team
from unit.settings.given import committed, given, slug

if TYPE_CHECKING:
    from pathlib import Path

DEFAULT = "Lem's default"
TEAM = ".lem/settings.toml"
LOCAL = ".lem/settings.local.toml"
HOME = "~/config/lem/settings.toml"
MACHINE = "~/config/lem/machine.toml"


def refused(root: Path, **files: str) -> Refusal:
    """The refusal of the settings the case writes."""
    with pytest.raises(Refusal) as caught:
        given(root, **files).loaded()
    return caught.value


def test_with_no_file_every_value_is_lems_default(tmp_path: Path) -> None:
    found = given(tmp_path).loaded()
    assert found.settings.branch.land == "agent"
    assert found.settings.branch.one_lab == "agent"
    assert found.settings.branch.history == "squash"
    assert found.settings.state.keep_days == 30
    assert found.settings.naps.on is False
    assert found.settings.jev.findings is True
    assert found.settings.paths.plans == "docs/plans"
    assert found.settings.paths.plan_file == "YYYY-MM-DD-<slug>.md"
    assert found.settings.paths.rulings == "docs/rulings.md"
    assert found.settings.seats.reviewer == "claude/opus:high"
    assert found.settings.seats.fallback == "claude/opus:high"
    assert found.settings.seats.brainstorm == "claude/fable:high"
    assert found.settings.seats.experts == (
        "claude/fable:high",
        "codex/gpt-6.3-astra:high",
    )
    assert found.settings.load.start == 40
    # Criterion 4 of docs/plans/2026-12-12-fewer-test-runs-at-once.md: 1 place of each kind.
    assert found.settings.load.slots == 1
    assert found.settings.corrections.collect is False
    assert found.settings.tracker is None
    assert found.settings.built == {}
    assert set(found.sources.values()) == {DEFAULT}


def test_the_teams_file_holds_24_keys() -> None:
    tables = [field.name for field in msgspec.structs.fields(Team)]
    assert sum(len(described.keys_of(Team, table)) for table in tables) == 24


def test_the_teams_file_holds_the_built_files_a_table_with_no_fixed_keys() -> None:
    tables = [field.name for field in msgspec.structs.fields(Team)]
    assert "built" in tables
    assert described.keys_of(Team, "built") == ()


@pytest.mark.parametrize(
    ("files", "code", "said"),
    [
        ({"team": "[tools]\nwebrev = true\n"}, "settings-key", "[tools] is no table"),
        ({"team": "[branch]\nbse = 'main'\n"}, "settings-key", "did you mean base?"),
        (
            {"team": "[paths]\nruling_file = 'x.md'\n"},
            "settings-key",
            "valid: plans, plan_file, rulings",
        ),
        ({"team": "[flow]\ntopic = []\n"}, "settings-key", "did you mean topics?"),
        (
            {"team": "[tracker]\nkind = 'github'\nteam = 'x'\n"},
            "settings-key",
            "tracker.team",
        ),
        (
            {"local": "[checks]\ncommands = []\n"},
            "table-place",
            f"move [checks] to {TEAM}",
        ),
        ({"local": "[corrections]\ncollect = true\n"}, "table-place", MACHINE),
        (
            {"local": "[built]\n'dist/app.js' = 'npm run build'\n"},
            "table-place",
            f"move [built] to {TEAM}",
        ),
        (
            {"home": "[built]\n'dist/app.js' = 'npm run build'\n"},
            "table-place",
            f"move [built] to {TEAM}",
        ),
        ({"machine": "[seats]\nreviewer = 'x'\n"}, "table-place", HOME),
        ({"home": "[state]\nkeep_days = 3\n"}, "table-place", f"{TEAM} or {LOCAL}"),
        ({"team": "[load]\nstart = 3\n"}, "table-place", MACHINE),
        ({"team": "[ask]\nstyle = 'bold'\n"}, "table-place", HOME),
        ({"team": "[branch\n"}, "settings-toml", "is not TOML"),
    ],
    ids=slug,
)
def test_a_table_or_key_out_of_place_is_refused_with_the_place_or_the_nearest(
    tmp_path: Path, files: dict[str, str], code: str, said: str
) -> None:
    found = refused(tmp_path, **files)
    assert found.code == code
    assert said in f"{found.why} {found.fix}"


@pytest.mark.parametrize("place", ["local", "home"])
@pytest.mark.parametrize(
    "line",
    ["land = 'agent'", "base = 'main'", "protected = ['main']"],
    ids=slug,
)
def test_his_own_file_says_of_the_branch_only_that_the_merge_is_his(
    tmp_path: Path, place: str, line: str
) -> None:
    found = refused(tmp_path, **{place: f"[branch]\n{line}\n"})
    assert found.fix == OWN_LAND
    assert found.why.startswith(LOCAL if place == "local" else HOME)


BASE = "[branch]\nbase = 'main'\n"
OWNER = "[branch]\nland = 'owner'\n"
# The files of a case, who merges, the file that says so, and whether only his own files do.
LAND_ROWS = (
    ({"team": f"{BASE}land = 'agent'\n", "local": OWNER}, "owner", LOCAL, True),
    ({"team": f"{BASE}land = 'agent'\n", "home": OWNER}, "owner", HOME, True),
    ({"team": f"{BASE}land = 'owner'\n"}, "owner", TEAM, False),
    ({"team": f"{BASE}land = 'owner'\n", "local": OWNER}, "owner", LOCAL, False),
    ({"team": f"{BASE}land = 'agent'\n"}, "agent", TEAM, False),
)


@pytest.mark.parametrize(
    ("files", "land", "source", "own"),
    LAND_ROWS,
    ids=("local", "home", "team", "team-and-local", "team-agent"),
)
def test_owner_in_any_file_that_may_say_it_wins_over_the_teams_agent(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    files: dict[str, str],
    land: str,
    source: str,
    *,
    own: bool,
) -> None:
    setup = given(tmp_path, **files)
    committed(monkeypatch, {})
    monkeypatch.setenv("HOME", setup.environ["HOME"])
    monkeypatch.setenv("XDG_CONFIG_HOME", setup.environ["XDG_CONFIG_HOME"])
    found = setup.loaded()
    assert found.settings.branch.land == land
    assert found.sources["branch.land"] == source
    assert found.own_land is own
    landed = landing.landing_of(setup.checkout)
    assert (landed.land, landed.own_land) == (land, own)


def test_a_file_that_still_names_branch_careful_is_refused_as_any_unknown_key(
    tmp_path: Path,
) -> None:
    found = refused(tmp_path, team="[branch]\nland = 'agent'\ncareful = 'agent'\n")
    assert (found.code, found.why, found.fix) == (
        "settings-key",
        f"{TEAM}: branch.careful is no key of [branch]",
        "valid: base, land, one_lab, history, protected",
    )


@pytest.mark.parametrize("name", [LOCAL, TEAM], ids=("local", "team"))
def test_a_file_that_is_not_utf8_is_refused_by_name(tmp_path: Path, name: str) -> None:
    setup = given(tmp_path)
    (setup.checkout / name).write_bytes(b"[naps]\non = false # \xff\n")
    with pytest.raises(Refusal) as caught:
        setup.loaded()
    assert "is not UTF-8" in caught.value.why
    assert caught.value.why.startswith(f"{name} ")


@pytest.mark.parametrize(
    ("team", "fix"),
    [
        ("[branch]\nland = 'robot'\n", '"agent" or "owner"'),
        (
            "[branch]\none_lab = 'experts'\n",
            '"agent" or "owner", who merges a change whose decision experts',
        ),
        ("[branch]\nhistory = 'rebase'\n", '"squash" or "keep"'),
        ("[branch]\nbase = ''\n", "branch.base"),
        ("[checks]\ncommands = 'make test'\n", "checks.commands"),
        ("[checks]\ncommands = ['make', ' ']\n", "checks.commands"),
        ("[checks]\nsetup = ['']\n", "checks.setup"),
        ("[flow]\ntopics = 'money'\n", "flow.topics"),
        ("[state]\nkeep_days = 0\n", "state.keep_days"),
        ("[state]\nkeep_days = true\n", "state.keep_days"),
        ("[state]\nkeep_days = 1.5\n", "state.keep_days"),
        ("[tracker]\nkind = 'jira'\n", "tracker.kind"),
        ("[tracker]\n", "tracker.kind"),
        ("[jev]\nfindings = 'no'\n", "jev.findings"),
        ("[naps]\non = 'yes'\n", "naps.on"),
        ("[checks]\ntests = '.venv/bin/python -I -B tests'\n", "checks.tests"),
    ],
    ids=slug,
)
def test_a_wrong_value_is_refused_with_what_its_key_takes(
    tmp_path: Path, team: str, fix: str
) -> None:
    found = refused(tmp_path, team=team)
    assert found.code == "settings"
    assert fix in found.fix
    assert TEAM in found.why


WRONG_BUILT = {
    "absolute": "'/tmp/app.js' = 'make'",
    "up": "'../app.js' = 'make'",
    "up-inside": "'dist/../app.js' = 'make'",
    "here": "'./app.js' = 'make'",
    "folder": "'dist/' = 'make'",
    "empty-part": "'dist//app.js' = 'make'",
    "blank-command": "'dist/app.js' = ' '",
    "list-command": "'dist/app.js' = ['make']",
}


@pytest.mark.parametrize("line", WRONG_BUILT.values(), ids=WRONG_BUILT.keys())
def test_a_wrong_built_line_is_refused_with_what_the_table_takes(
    tmp_path: Path, line: str
) -> None:
    found = refused(tmp_path, team=f"[built]\n{line}\n")
    assert found.code == "settings"
    assert found.fix.startswith("built.PATH: a file relative to the root")
    assert TEAM in found.why


def test_built_as_a_list_is_refused_with_what_the_table_takes(tmp_path: Path) -> None:
    found = refused(tmp_path, team="built = ['dist/app.js']\n")
    assert found.code == "settings"
    assert found.fix.startswith("built.PATH")


@pytest.mark.parametrize(
    ("team", "said"),
    [
        ("[branch]\nbase = 'main'\nprotected = ['main']\n", "no task could land"),
        ("[paths]\nplans = '/tmp/plans'\n", "is absolute"),
        ("[paths]\nplans = '../elsewhere'\n", "leaves the checkout"),
        ("[paths]\nplans = '.'\n", "is its root"),
        # C124: the refusal names the key and the value it refused
        pytest.param(
            "[paths]\nrulings = '/tmp/rulings.md'\n",
            "paths.rulings = '/tmp/rulings.md'",
            id="paths-rulings-tmp-rulings-md-paths-rulings-tmp-rulings-md-is-absolute",
        ),
        pytest.param(
            "[paths]\nrulings = '../rulings.md'\n",
            "paths.rulings = '../rulings.md'",
            id="paths-rulings-rulings-md-paths-rulings-rulings-md-leaves-the-chec",
        ),
        pytest.param(
            "[paths]\nrulings = 'docs/../../rulings.md'\n",
            "paths.rulings = 'docs/../../rulings.md'",
            id="paths-rulings-docs-rulings-md-paths-rulings-docs-rulings-md-leaves-the",
        ),
        ("[paths]\nrulings = 'docs/rulings'\n", "no markdown file"),
        ("[paths]\nplan_file = 'YYYY-MM-DD.md'\n", "<slug> not once"),
        ("[paths]\nplan_file = 'plans/<slug>.md'\n", "holds a folder"),
        ("[paths]\nplan_file = '<slug>.txt'\n", "does not end with .md"),
        ("[paths]\nplan_file = '<slug>-<day>.md'\n", "a token Lem does not know"),
        ("[paths]\nplan_file = 'YYYY-YYYY-<slug>.md'\n", "holds YYYY twice"),
    ],
    ids=slug,
)
def test_a_value_its_type_takes_and_a_rule_does_not_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, team: str, said: str
) -> None:
    committed(monkeypatch, {})
    found = refused(tmp_path, team=team)
    assert said in found.why


def test_the_rulings_file_may_not_be_a_folder(tmp_path: Path) -> None:
    setup = given(tmp_path, team="[paths]\nrulings = 'docs/rulings.md'\n")
    (setup.checkout / "docs" / "rulings.md").mkdir(parents=True)
    with pytest.raises(Refusal, match="no markdown file"):
        setup.loaded()


@pytest.mark.parametrize(
    ("line", "said"),
    [
        ("reviewer = 'codex'", "names no model and no effort"),
        ("reviewer = 'codex/gpt-6.2-sol'", "names no effort"),
        ("planner = 'codex/gpt-6.2-sol:high'", "must be claude"),
        ("reviewer = 'codex/gpt:high:low'", "holds 2 `:`"),
        ("reviewer = 'codex/gpt high'", "holds a space"),
        ("reviewer = 'gemini/pro:high'", "names the agent 'gemini'"),
        ("merger = 'claude/:high'", "an empty model"),
        ("session = 'codex:high'", "must be claude"),
        ("experts = ['claude/fable']", "names no effort"),
        ("fallback = 'claude'", "names no model and no effort"),
        ("brainstorm = 'claude/fable'", "names no effort"),
        ("brainstorm = 'claude'", "names no model and no effort"),
    ],
    ids=slug,
)
def test_a_seat_that_does_not_read_by_its_rule_is_refused(
    tmp_path: Path, line: str, said: str
) -> None:
    found = refused(tmp_path, team=f"[seats]\n{line}\n")
    assert said in found.why
    assert "agent/model:effort" in found.fix


@pytest.mark.parametrize(
    ("line", "fix"),
    [
        (
            "experts = ['claude/a:b', 'codex/c:d', 'claude/e:f']",
            "one or two whole seats",
        ),
        ("experts = []", "one or two whole seats"),
        ("fallback = true", "or false"),
        ("reviewer = { agent = 'codex' }", "a whole seat"),
    ],
    ids=slug,
)
def test_a_seat_of_another_form_is_refused_with_the_seat_form(
    tmp_path: Path, line: str, fix: str
) -> None:
    found = refused(tmp_path, team=f"[seats]\n{line}\n")
    assert fix in found.fix


def test_the_merger_and_the_session_may_leave_out_a_part_and_the_fallback_may_be_off(
    tmp_path: Path,
) -> None:
    team = "[seats]\nmerger = 'codex'\nsession = 'claude:high'\nfallback = false\n"
    found = given(tmp_path, team=team).loaded()
    assert found.settings.seats.merger == "codex"
    assert found.settings.seats.fallback is False


@pytest.mark.parametrize("place", ["local", "team", "home"])
def test_a_brainstorm_seat_of_another_agent_is_refused_in_each_file(
    tmp_path: Path, place: str
) -> None:
    files = {place: "[seats]\nbrainstorm = 'codex/gpt-6.2-astra:high'\n"}
    found = refused(tmp_path, **files)
    assert found.code == "settings"
    assert "seats.brainstorm = 'codex/gpt-6.2-astra:high'" in found.why
    assert "it must be claude: the brainstorm runs in Claude Code only" in found.why


def test_a_wrong_seat_in_a_farther_file_is_refused_too(tmp_path: Path) -> None:
    found = refused(
        tmp_path,
        team="[seats]\nreviewer = 'codex/gpt-6.2-sol:high'\n",
        home="[seats]\nreviewer = 'codex'\n",
    )
    assert HOME in found.why


def test_each_seat_comes_from_the_nearest_file_that_names_it(tmp_path: Path) -> None:
    found = given(
        tmp_path,
        local="[seats]\nreviewer = 'codex/a:high'\n",
        team="[seats]\nreviewer = 'codex/b:high'\nplanner = 'claude/b:high'\n",
        home="[seats]\nreviewer = 'codex/c:high'\nplanner = 'claude/c:high'\n"
        "merger = 'codex:low'\nexperts = ['claude/fable:low']\n",
    ).loaded()
    assert found.settings.seats.reviewer == "codex/a:high"
    assert found.sources["seats.reviewer"] == LOCAL
    assert found.settings.seats.planner == "claude/b:high"
    assert found.sources["seats.planner"] == TEAM
    assert found.settings.seats.merger == "codex:low"
    assert found.sources["seats.merger"] == HOME
    assert found.settings.seats.experts == ("claude/fable:low",)
    assert found.sources["seats.experts"] == HOME
    assert found.sources["seats.session"] == DEFAULT


@pytest.mark.parametrize(
    ("team_days", "local_days"),
    [(30, 7), (7, 90)],
    ids=slug,
)
def test_the_local_files_days_win_lower_or_higher(
    tmp_path: Path, team_days: int, local_days: int
) -> None:
    found = given(
        tmp_path,
        team=f"[state]\nkeep_days = {team_days}\n",
        local=f"[state]\nkeep_days = {local_days}\n",
    ).loaded()
    assert found.settings.state.keep_days == local_days
    assert found.sources["state.keep_days"] == LOCAL


def test_the_local_file_may_say_no_to_the_naps_and_nothing_else(tmp_path: Path) -> None:
    found = given(
        tmp_path, team="[naps]\non = true\n", local="[naps]\non = false\n"
    ).loaded()
    assert found.settings.naps.on is False
    assert found.sources["naps.on"] == LOCAL
    with pytest.raises(Refusal, match=r"naps\.on"):
        given(tmp_path / "yes", local="[naps]\non = true\n").loaded()


def test_the_team_names_the_naps_jev_and_the_tracker(tmp_path: Path) -> None:
    team = "[naps]\non = true\n[jev]\nfindings = false\n[tracker]\nkind = 'github'\n"
    found = given(tmp_path, team=team).loaded()
    assert found.settings.naps.on is True
    assert found.settings.jev.findings is False
    assert found.settings.tracker is not None
    assert found.settings.tracker.kind == "github"
    assert found.sources["jev.findings"] == TEAM
    assert found.sources["tracker.kind"] == TEAM


def test_the_team_names_the_starts_of_its_test_commands(tmp_path: Path) -> None:
    assert given(tmp_path / "none").loaded().settings.checks.tests == ()
    team = "[checks]\ntests = ['.venv/bin/python -I -B tests', 'npm test']\n"
    found = given(tmp_path / "two", team=team).loaded()
    assert found.settings.checks.tests == (".venv/bin/python -I -B tests", "npm test")
    assert found.sources["checks.tests"] == TEAM


BOARD_APP = "skills/lem/assets/vendor/board-app.js"
BOARD_BUILD = (
    "npm --prefix tools/board-kit ci &&\n"
    "npm --prefix tools/board-kit run build -- --keep-icons\n"
)


def test_the_team_names_each_built_file_and_its_command(tmp_path: Path) -> None:
    quotes = "'" * 3
    team = (
        f"[built]\n'{BOARD_APP}' = {quotes}\n{BOARD_BUILD}{quotes}\n"
        "'dist/app.js.map' = 'npm run build'\n"
    )
    found = given(tmp_path, team=team).loaded()
    assert found.settings.built == {
        BOARD_APP: BOARD_BUILD,
        "dist/app.js.map": "npm run build",
    }
    assert found.sources["built.dist/app.js.map"] == TEAM
    team_built = load.team_of(given(tmp_path / "team", team=team).checkout).built
    assert team_built == found.settings.built


def test_a_tasks_branch_that_adds_a_built_file_adds_none_to_the_team(
    tmp_path: Path,
) -> None:
    base = b"[branch]\nbase = 'main'\n[built]\n'dist/app.js' = 'npm run build'\n"
    repo = RealRepo.init(tmp_path / "repo", {".lem/settings.toml": base})
    worktree = tmp_path / "task"
    run_git(repo.checkout, "worktree", "add", "--quiet", "-b", "task", str(worktree))
    (worktree / TEAM).write_text(
        "[branch]\nbase = 'main'\n[built]\n'dist/app.js' = 'npm run build'\n"
        "'dist/other.js' = 'touch src/app.js'\n"
    )
    run_git(worktree, "commit", "--quiet", "--all", "--message", "a built line")
    assert load.team_of(repo.checkout).built == {"dist/app.js": "npm run build"}
    run_git(repo.checkout, "worktree", "remove", "--force", str(worktree))
    run_git(repo.checkout, "checkout", "--quiet", "task")
    assert load.team_of(repo.checkout).built == {"dist/app.js": "npm run build"}


@pytest.mark.parametrize(
    ("machine", "said"),
    [
        ("[load]\nstart = -1\n", "load.start"),
        ("[corrections]\ncollect = 'yes'\n", "corrections.collect"),
        ("[serve]\nport = 70000\n", "serve.port"),
        ("[peers]\nMac = 4537\n", "peers"),
        ("[load]\nstrat = 3\n", "did you mean start?"),
    ],
    ids=slug,
)
def test_a_wrong_value_of_the_machines_file_is_refused_with_its_fix(
    tmp_path: Path, machine: str, said: str
) -> None:
    found = refused(tmp_path, machine=machine)
    assert said in f"{found.why} {found.fix}"
    assert MACHINE in found.why


def test_the_machines_values_hold_with_their_source(tmp_path: Path) -> None:
    machine = (
        "[load]\nstart = 0\nslots = 3\n[corrections]\ncollect = true\n"
        "[peers]\nstudio = 4537\n"
    )
    found = given(tmp_path, machine=machine).loaded()
    assert found.settings.load.start == 0
    assert (found.settings.load.slots, found.sources["load.slots"]) == (3, MACHINE)
    assert found.settings.corrections.collect is True
    assert found.settings.peers == {"studio": 4537}
    assert found.sources["corrections.collect"] == MACHINE
    assert found.sources["peers.studio"] == MACHINE


def test_outside_a_repository_only_the_home_files_are_read(tmp_path: Path) -> None:
    setup = given(tmp_path, home="[ask]\nstyle = 'bold'\n")
    found = load.settings_of(None, setup.environ)
    assert found.settings.ask.style == "bold"
    assert found.sources["ask.style"] == HOME


def test_team_of_reads_the_teams_file_and_base_of_names_the_base(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    committed(monkeypatch, {})
    setup = given(tmp_path, team="[branch]\nbase = 'trunk'\n")
    assert load.base_of(load.team_of(setup.checkout)) == "trunk"
    with pytest.raises(Refusal) as caught:
        load.base_of(load.team_of(given(tmp_path / "none").checkout))
    assert caught.value.code == "no-base"
    with pytest.raises(Refusal) as missing:
        load.team_of(tmp_path / "nowhere")
    assert missing.value.code == "no-settings"


def test_the_main_checkout_on_another_branch_reads_the_bases_commit(
    tmp_path: Path,
) -> None:
    base = b"[branch]\nbase = 'main'\nland = 'agent'\n"
    repo = RealRepo.init(tmp_path / "repo", {".lem/settings.toml": base})
    run_git(repo.checkout, "checkout", "--quiet", "-b", "colleague")
    (repo.checkout / TEAM).write_text("[branch]\nbase = 'main'\nland = 'owner'\n")
    environ = {"HOME": str(tmp_path), "XDG_CONFIG_HOME": str(tmp_path / "config")}
    found = load.settings_of(repo.checkout, environ)
    assert found.settings.branch.land == "agent"
    assert found.sources["branch.land"].startswith("main@")
    assert found.notice is not None
    assert "the main checkout is not on main" in found.notice
    run_git(repo.checkout, "checkout", "--quiet", "main")
    (repo.checkout / TEAM).write_text("[branch]\nbase = 'main'\nland = 'owner'\n")
    on_base = load.settings_of(repo.checkout, environ)
    assert on_base.settings.branch.land == "owner"
    assert on_base.sources["branch.land"] == TEAM
    assert on_base.notice is None


def committed_on(repo: RealRepo, branch: str, text: str) -> None:
    """A commit of the team's file on `branch`, made from `main`, in the main checkout."""
    run_git(repo.checkout, "checkout", "--quiet", "-B", branch, "main")
    (repo.checkout / TEAM).write_text(text)
    run_git(
        repo.checkout,
        "commit",
        "--quiet",
        "--all",
        "--message",
        f"settings of {branch}",
    )


def origin_head(repo: RealRepo, branch: str) -> None:
    """Origin's default branch, as git keeps it."""
    remotes = repo.checkout / ".git" / "refs" / "remotes" / "origin"
    remotes.mkdir(parents=True, exist_ok=True)
    (remotes / "HEAD").write_text(f"ref: refs/remotes/origin/{branch}\n")


@pytest.mark.parametrize(
    "topic_names", ["main", "topic"], ids=("names-main", "names-itself")
)
def test_the_base_the_defaults_file_names_gives_the_rules_on_another_branch(
    tmp_path: Path, topic_names: str
) -> None:
    main = b"[branch]\nbase = 'release'\nland = 'agent'\n"
    repo = RealRepo.init(tmp_path / "repo", {".lem/settings.toml": main})
    origin_head(repo, "main")
    committed_on(repo, "release", "[branch]\nbase = 'release'\nland = 'owner'\n")
    run_git(repo.checkout, "checkout", "--quiet", "-B", "topic", "main")
    (repo.checkout / TEAM).write_text(
        f"[branch]\nbase = '{topic_names}'\nland = 'agent'\n"
    )
    environ = {"HOME": str(tmp_path), "XDG_CONFIG_HOME": str(tmp_path / "config")}
    found = load.settings_of(repo.checkout, environ)
    assert found.settings.branch.land == "owner"
    assert found.sources["branch.land"].startswith("release@")
    assert found.notice is not None
    assert "not on release" in found.notice


def test_a_base_named_with_no_file_of_its_own_is_refused(tmp_path: Path) -> None:
    main = b"[branch]\nbase = 'gone'\n"
    repo = RealRepo.init(tmp_path / "repo", {".lem/settings.toml": main})
    origin_head(repo, "main")
    run_git(repo.checkout, "checkout", "--quiet", "-b", "topic")
    environ = {"HOME": str(tmp_path), "XDG_CONFIG_HOME": str(tmp_path / "config")}
    with pytest.raises(Refusal) as caught:
        load.settings_of(repo.checkout, environ)
    assert caught.value.code == "settings-base"
    assert "gone" in caught.value.why


def test_a_wrong_line_on_the_base_says_where_its_fix_counts(tmp_path: Path) -> None:
    main = b"[branch]\nbase = 'main'\nland = 'robot'\n"
    repo = RealRepo.init(tmp_path / "repo", {".lem/settings.toml": main})
    run_git(repo.checkout, "checkout", "--quiet", "-b", "topic")
    (repo.checkout / TEAM).write_text("[branch]\nbase = 'main'\n")
    environ = {"HOME": str(tmp_path), "XDG_CONFIG_HOME": str(tmp_path / "config")}
    with pytest.raises(Refusal) as caught:
        load.settings_of(repo.checkout, environ)
    assert "a fix counts once it is committed on main" in caught.value.fix


SEAT_LINES = (
    ("reviewer", "codex/r-{0}:high"),
    ("planner", "claude/p-{0}:high"),
    ("merger", "codex:{0}"),
    ("session", "claude:{0}"),
    ("fallback", "claude/f-{0}:high"),
    ("brainstorm", "claude/b-{0}:high"),
)
PLACES = (("local", LOCAL), ("team", TEAM), ("home", HOME))


@pytest.mark.parametrize(
    ("seat", "line"), SEAT_LINES, ids=[one for one, _ in SEAT_LINES]
)
def test_each_seat_from_each_of_the_four_places(
    tmp_path: Path, seat: str, line: str
) -> None:
    for skipped in range(len(PLACES) + 1):
        files = {
            place: f"[seats]\n{seat} = '{line.format(place)}'\n"
            for place, _ in PLACES[skipped:]
        }
        found = given(tmp_path / str(skipped), **files).loaded()
        if skipped == len(PLACES):
            assert found.sources[f"seats.{seat}"] == DEFAULT
            continue
        place, name = PLACES[skipped]
        assert getattr(found.settings.seats, seat) == line.format(place)
        assert found.sources[f"seats.{seat}"] == name


def test_a_branch_keeps_its_commits_and_its_owner_merges_when_the_file_says_so(
    tmp_path: Path,
) -> None:
    found = given(
        tmp_path, team="[branch]\nhistory = 'keep'\nland = 'owner'\n"
    ).loaded()
    assert (found.settings.branch.history, found.settings.branch.land) == (
        "keep",
        "owner",
    )
    assert found.sources["branch.history"] == TEAM
