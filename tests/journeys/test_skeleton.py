"""The walking skeleton of the landing: one fast-track task from `lem task open` to `landed`,
on a real repository and `LocalForge`, with the commands an agent runs, each through the tree in
this process (`lem.cli.lazy.main`) with `--repo` to the test's own repository.

Then the same journey cut off after each effect, before its record (`Killed`, as a process
killed there), and run on: `lem land next` names the cut step again from what git and the forge
show, the cut command runs again, and no effect is done twice (the forge's merge calls are
counted, as trial R5 does).

The owner keeps what is his through the landing's end (C062 of
`docs/plans/2026-12-11-suite-git-acts-and-cleanup.md`): his own branch `owner-notes` at the
task's tip with no worktree, and his own linked worktree on `owner-wip` at a commit of its own,
stay where they were after the merge, `lem land merged` and the cleanup, and the main checkout
follows origin's `main`. Up to the proposal (C072 of `docs/plans/2026-12-11-suite-task-start.md`),
the task's session opens with no focus, the owner's own session stays the selected one, the main
checkout keeps its HEAD and its status, and origin gets the task's branch alone.

The ports are bound by the test (`wiring.bound` replaced): real git through `lem.adapters.
git_cli`, and `LocalForge` over the repository's origin. The working directory is a temporary
folder in no repository, so a call that forgot `--repo` touches nothing.
"""

import functools
import json
import signal
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import pytest

from fakes.forge import LocalForge
from fakes.harness import FakeHarness
from fakes.outside import FakeJudge, FakeTracker
from fakes.repo import RealRepo, git_env, run_git
from fakes.terminal import FakeTerminal
from journeys.explaining import before_proposal, drafted
from lem.adapters import git_cli
from lem.app import wiring
from lem.app.landing import checks_run, frame
from lem.board import workspaces
from lem.cli import lazy
from lem.kernel import files
from lem.ports.faults import Unanswered
from lem.ports.place import Place
from lem.ports.terminal import Pane
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.cli import parsing, reading, shapes

if TYPE_CHECKING:
    from collections.abc import Callable

    from lem.ports.forge import Forge
    from lem.ports.forge_facts import MergeMethod, MergeText
    from lem.ports.git import Git
    from lem.records.landing.checks import Outcome
    from lem.records.record import Record
    from lem.store.tasks import Change

type Envelope = dict[str, Any]
TREE = shapes.tree()

SLUG = "readme-says-receive"
BRANCH = f"docs/{SLUG}"
SETTINGS = b"""[branch]
base = "main"
land = "agent"
history = "squash"

[checks]
commands = ["grep -q receive README.md", "test -f README.md"]
"""
CRITERIA = """## Acceptance criteria

Size: small, because it is one word of the README.

1. The README says receive, not recieve.
"""
NO_TEST = "   - no test: the change keeps behavior; the suite holds it\n"
# The review agent's record, in the form `prompts/review.md` gives it; its attempt and tip are
# the ones `lem land read` printed. Its defect outside the change is cheap: a line of the pull
# request, which `file` writes no item and no commit for (an item is
# `tests/journeys/landing/test_review.py`'s).
REVIEW = {
    "kind": "read",
    "ran": [{"name": "claude", "why": "one read of one word"}],
    "left_out": [],
    "answered": ["claude"],
    "silent": [],
    "bar": [],
    "must_fix": 0,
    "must": [],
    "should": 0,
    "nit": 0,
    "outside": [
        {
            "where": "README.md",
            "title": "the README has no heading",
            "what": "README.md starts with a sentence",
            "bar": "cheap",
            "why": "a heading changes nothing a reader of one line needs",
        }
    ],
    "careful": False,
    "careful_why": "one word of the README reaches nothing that must never go wrong",
}
SUBJECT = "docs: the README says receive"
# A decision of the build's notes, under their `## Decisions` heading: the body of the pull
# request holds it, as well as the details.
DECIDED = "- the README keeps its one sentence: no reader asked for a second one"
# The review agent's sentence on a test whose failure on the base shows the change is absent.
SHOWN = "its assertion fails on the base, where the change is absent"
# The acts of the ports, after each of which a process may be killed before its record.
ACTS = frozenset(
    (
        "fetch",
        "rebase",
        "abort",
        "commit",
        "push",
        "worktree_add",
        "worktree_remove",
        "branch_delete",
        "fast_forward",
        "open_pull",
        "update_pull",
        "comment",
        "delete_comment",
        "merge",
        "delete_ref",
    )
)
# The acts of the journey with no cut, but its fetches: each once.
ONCE = Counter(
    (
        "worktree_add",
        "rebase",
        "push",
        "open_pull",
        "comment",
        "merge",
        # the line of the rule Lem merged by, put on the merged pull request (criterion 10 of
        # docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md)
        "update_pull",
        "fast_forward",
        "worktree_remove",
        "branch_delete",
        "delete_ref",
    )
)


def test_the_installed_lem_opens_and_reads_a_scratch_task(
    tmp_path: Path, own_home: Path
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {".lem/settings.toml": SETTINGS})
    listed = str(repo.checkout.resolve())
    # a repository no board command ran in, as after a wipe of Lem's home folder
    assert listed not in workspaces.listed(own_home)
    executable = Path(sys.prefix) / "bin" / "lem"
    argv = [str(executable), "--repo", str(repo.checkout), "task"]
    env = git_env()
    assert env["LEM_SERVE"] == "off"

    def call(*words: str) -> Envelope:
        ran = subprocess.run(
            [*argv, *words],
            capture_output=True,
            text=True,
            env=env,
            timeout=30,
            check=False,
        )
        assert ran.returncode == 0, (ran.stdout, ran.stderr)
        return json.loads(ran.stdout)

    ask = "Fix the word in the README."
    opened = call("open", SLUG, "--ask", ask)
    shown = call("show", SLUG)
    assert opened["ok"] is shown["ok"] is True
    assert shown["result"]["status"] == "shaping"
    record = tasks.read(repo.checkout / ".lem" / "state", SLUG)
    assert (record.task.ask, record.task.status) == (ask, "shaping")
    # the open put the main checkout on the list, whose server merges for the task
    assert workspaces.listed(own_home) == (listed,)


class Killed(BaseException):
    """The process ended between an effect and its record."""


@dataclass
class Acts:
    """Every act of the ports in order, and the act (its name and how many of that name came
    before it, counting from 1) after which the process is killed once."""

    done: list[str] = field(default_factory=list)
    cut: tuple[str, int] | None = None

    def after(self, name: str) -> None:
        """Count the act `name`; kill the process when it is the cut one."""
        self.done.append(name)
        if self.cut == (name, self.done.count(name)):
            self.cut = None
            raise Killed(name)

    def counted(self) -> Counter[str]:
        """How many times each act of a port but a fetch was done."""
        return Counter(name for name in self.done if name in ACTS and name != "fetch")


@dataclass
class Counted:
    """A port whose acts `Acts` counts and may cut after; its facts pass through."""

    inner: object
    acts: Acts

    def __getattr__(self, name: str) -> object:
        found = getattr(self.inner, name)
        if name not in ACTS:
            return found

        def acted(*args: object, **kwargs: object) -> object:
            outcome = found(*args, **kwargs)
            self.acts.after(name)
            return outcome

        return acted


@dataclass
class World:
    """The test's repository, its forge, the acts, its folder, the task's slug, and what one
    step tells the next (the brief's tip and base)."""

    repo: RealRepo
    forge: LocalForge
    acts: Acts
    folder: Path
    slug: str = SLUG
    terminal: FakeTerminal = field(default_factory=FakeTerminal)
    told: dict[str, str] = field(default_factory=dict)

    @property
    def checkout(self) -> Path:
        return self.repo.checkout

    @property
    def worktree(self) -> Path:
        return self.checkout / ".lem" / "worktrees" / self.slug

    @property
    def task_folder(self) -> Path:
        return self.checkout / ".lem" / "state" / "tasks" / self.slug

    def record(self) -> Envelope:
        return json.loads((self.task_folder / "task.json").read_text())

    def details(self) -> str:
        """The text of the proposal's details, the file the record's proposal names (as
        `merge_facts.texts_of` finds it); a record that names none fails here."""
        named = self.record()["landing"]["proposed"].get("details")
        assert named, "the record's proposal names no details file"
        return (self.task_folder / named).read_text()

    def written(self, name: str, body: object) -> str:
        """A file the agent writes for a command, outside the repository."""
        path = self.folder / name
        path.write_text(body if isinstance(body, str) else json.dumps(body))
        return str(path)


def under(text: str, heading: str) -> list[str]:
    """The lines of `text` under `heading`, up to the next heading or fold mark; a text
    without that heading fails here."""
    lines = text.splitlines()
    assert heading in lines, f"no {heading!r} in the text"
    after = lines[lines.index(heading) + 1 :]
    end = next(
        (at for at, line in enumerate(after) if line.startswith(("#", "<"))),
        len(after),
    )
    return after[:end]


def brief_facts(world: World, shown: Envelope) -> Envelope:
    """The facts of the merge agent's brief that `shown`, the envelope of `brief`, names:
    the one JSON block of the brief's file."""
    said = (world.task_folder / shown["result"]["brief"]).read_text()
    return json.loads(said.split("```json\n", 1)[1].split("\n```", 1)[0])


def made(folder: Path, monkeypatch: pytest.MonkeyPatch) -> World:
    """A repository with Lem's settings on `main`, its forge, and the ports bound to them."""
    files = {"README.md": b"The README says recieve.\n", ".lem/settings.toml": SETTINGS}
    repo = RealRepo.init(folder / "repo", files)
    acts = Acts()
    world = World(repo=repo, forge=LocalForge(remote=repo), acts=acts, folder=folder)
    place = Place(checkout=repo.checkout, home=folder / "home", environ=git_env())
    ports = wiring.Ports(
        git=cast("Git", Counted(git_cli.bind(place), acts)),
        forge=cast("Forge", Counted(world.forge, acts)),
        terminal=world.terminal,
        harness=FakeHarness(),
        tracker=FakeTracker(),
        judge=FakeJudge(),
    )
    monkeypatch.setattr(wiring, "bound", lambda place: ports)
    observed(monkeypatch, acts)
    monkeypatch.chdir(folder)
    return world


def observed(monkeypatch: pytest.MonkeyPatch, acts: Acts) -> None:
    """Count, and let a test cut after, the effects that are no act of a port: an artifact
    published, a record written (with what it newly holds), and one command of the checks."""
    publish, update, output_of = files.publish, tasks.update, checks_run.output_of

    def published(path: Path, body: bytes) -> str:
        made = publish(path, body)
        kind = "checks" if path.parent.name == "checks" else path.name.split("-")[0]
        acts.after(f"publish:{kind}")
        return made

    def written(state: Path, slug: str, change: Change, expect: int) -> Record:
        before = tasks.read(state, slug).landing
        after = update(state, slug, change, expect)
        for name in news(before, after.landing):
            acts.after(f"write:{name}")
        return after

    def ran(context: frame.Context, command: str) -> tuple[int, bytes]:
        made = output_of(context, command)
        acts.after("command")
        return made

    monkeypatch.setattr(files, "publish", published)
    monkeypatch.setattr(tasks, "update", written)
    monkeypatch.setattr(checks_run, "output_of", ran)


def news(before: Landing | None, after: Landing | None) -> list[str]:
    """What a write newly holds of the landing: the push, the intent, the merge, the end."""
    if after is None:
        return []
    was = before or Landing()
    found = [
        ("pushed", after.pushed and after.pushed != was.pushed),
        ("intent", after.intent and not was.intent),
        ("merged", after.merged and not was.merged),
        ("ended", after.phase == "ended" and was.phase != "ended"),
    ]
    return [name for name, new in found if new]


def lem(capsys: pytest.CaptureFixture[str], where: Path, *argv: str) -> Envelope:
    """`lem --repo WHERE ARGV` in this process: its envelope, with its exit code."""
    code = lazy.main(["--repo", str(where), *argv])
    out = capsys.readouterr().out
    return {**json.loads(out), "code": code}


type Step = Callable[[pytest.CaptureFixture[str], World], Envelope]


def command(*argv: str, inside: bool = False) -> Step:
    """`lem ARGV` with the task's slug for SLUG, run in the main checkout or, `inside`, in
    the task's worktree."""

    def run(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
        words = [world.slug if word == "SLUG" else word for word in argv]
        return lem(capsys, world.worktree if inside else world.checkout, *words)

    return run


def criteria(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """The task's session writes the criterion into the task's folder."""
    (world.task_folder / "criteria.md").write_text(CRITERIA)
    return {"ok": True}


def built(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """The builder's change, committed on the task's branch, and its criterion's line."""
    (world.worktree / "README.md").write_text("The README says receive.\n")
    run_git(world.worktree, "commit", "--quiet", "--all", "--message", "docs: receive")
    with (world.task_folder / "criteria.md").open("a") as found:
        found.write(NO_TEST)
    return {"ok": True}


def teammate(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """A teammate's commit on the base, so that the landing rebases."""
    world.repo.outside_commit("main", {"NOTES.md": b"a teammate's note\n"})
    return {"ok": True}


def due_read(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """What review is due; its attempt, its tip and the verdict on each test of its proof go
    to the review's record."""
    envelope = lem(capsys, world.checkout, "land", "read", world.slug)
    world.told.update(tip=envelope["result"]["tip"])
    world.told.update(attempt=str(envelope["result"]["attempt"]))
    world.told.update(proof=json.dumps(proven(envelope["result"]["brief"])))
    return envelope


def proven(brief: dict[str, Any]) -> list[dict[str, Any]]:
    """The review agent's verdict on each test of the proof that a review's `brief` gives: its
    failure on the base shows the change is absent (`prompts/review.md`, step 7)."""
    tests = brief["inputs"].get("proof", [])
    return [{"evidence": one["evidence"], "shows": True, "why": SHOWN} for one in tests]


def review(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """The review agent's record of its read, for the attempt and tip that are due."""
    said = {**REVIEW, "attempt": int(world.told["attempt"]), "tip": world.told["tip"]}
    said["proof"] = json.loads(world.told.get("proof", "[]"))
    record = world.written("review.json", said)
    return lem(capsys, world.checkout, "land", "read", world.slug, "--record", record)


def explained(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """The builder of the explainer page writes its drafts where `lem land explainer` names
    them, and the session keeps them with the `--made` command it names."""
    told = lem(capsys, world.checkout, "land", "explainer", world.slug)
    return lem(capsys, world.checkout, "land", "explainer", world.slug, *drafted(told))


def proposal(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """The pull request, with the agent's title and notes, after the step `explainer` when
    `lem land next` names it."""
    before_proposal(functools.partial(lem, capsys, world.checkout), world.slug)
    notes = world.written("notes.md", "none\n")
    title = ("--title", SUBJECT, "--notes", notes)
    return lem(capsys, world.checkout, "land", "propose", world.slug, *title)


def brief(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """The merge agent's brief; its tip, base and dispatch go to the reply."""
    envelope = lem(capsys, world.checkout, "land", "merge-review", world.slug)
    result = envelope["result"]
    world.told.update(
        tip=result["tip"], base=result["base"], dispatch=str(result["dispatch"])
    )
    return envelope


def reply(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """The merge agent's reply to the brief, with its tip, base and dispatch."""
    said = world.written(
        "reply.md", "Verdict: merge\n\nOne word; the checks and the read hold.\n"
    )
    pinned = ("--tip", world.told["tip"], "--base", world.told["base"])
    words = ("--file", said, *pinned, "--dispatch", world.told["dispatch"])
    return lem(capsys, world.checkout, "land", "merge-review", world.slug, *words)


# The journey, one command or one act of an agent at a time, each with the step `lem land
# next` names before it (None before the landing).
JOURNEY: tuple[tuple[str | None, Step], ...] = (
    (None, command("task", "open", "SLUG", "--ask", "the README says recieve; fix it")),
    (
        None,
        command(
            "task",
            "read",
            "SLUG",
            "--type",
            "docs",
            "--why",
            "a word of the README",
            "--track",
            "small",
            "--then",
            "fast",
        ),
    ),
    (None, criteria),
    (None, command("criteria", "approve", "SLUG", "--small")),
    (None, command("task", "worktree", "SLUG")),
    (None, command("task", "move", "SLUG", "building", "--line", "one builder")),
    (None, built),
    (None, command("criteria", "record", "SLUG", inside=True)),
    (None, teammate),
    (None, command("task", "move", "SLUG", "ready", "--line", "built", inside=True)),
    ("start", command("land", "start", "SLUG")),
    ("base", command("land", "base", "SLUG")),
    ("checks", command("land", "checks", "SLUG")),
    ("read", due_read),
    ("read", review),
    ("file", command("land", "file", "SLUG")),
    ("explainer", explained),
    ("propose", proposal),
    ("merge-review", brief),
    ("merge-review", reply),
    ("merge", command("land", "merge", "SLUG", "--by", "merger", "--message", SUBJECT)),
    ("merged", command("land", "merged", "SLUG")),
    ("clean", command("land", "clean", "SLUG")),
)
next_step = command("land", "next", "SLUG")


def due(capsys: pytest.CaptureFixture[str], world: World) -> str:
    """The step `lem land next` names."""
    return str(next_step(capsys, world)["result"]["step"])


def parses(envelope: Envelope) -> None:
    """The envelope's next command is a line the tree takes, its inputs as placeholders."""
    command = envelope.get("next", {}).get("command")
    if command is None:
        return
    line = reading.Line("next", 1, command, span=False)
    assert reading.verdict(line, TREE) == [], command
    assert parsing.clicks_word(line) is None, command


def after_kill(capsys: pytest.CaptureFixture[str], world: World, at: int) -> bool:
    """After a kill in the step at `at`: whether that step is due again; else the write it
    was killed after ended it, and the next one is due."""
    verb = JOURNEY[at][0]
    envelope = next_step(capsys, world)
    parses(envelope)
    found = envelope["result"]["step"]
    if found == verb:
        return True
    later = [name for name, _ in JOURNEY[at + 1 :] if name is not None and name != verb]
    assert found == (later[0] if later else "done"), (verb, found)
    return False


def journey(capsys: pytest.CaptureFixture[str], world: World) -> list[str]:
    """The whole journey: after a kill, the cut step is due again and its command runs again,
    or the write it was killed after ended it. Gives the steps that were cut."""
    cut: list[str] = []
    for at, (verb, step) in enumerate(JOURNEY):
        try:
            envelope = step(capsys, world)
        except Killed:
            capsys.readouterr()
            cut.append(verb or "task")
            if verb is not None and not after_kill(capsys, world, at):
                continue
            envelope = step(capsys, world)
        assert envelope["ok"] is True, envelope
        parses(envelope)
    return cut


def assert_landed(world: World) -> None:
    """The task landed, its landing ended, and nothing of it is left but the base's commit."""
    found = world.record()
    assert found["task"]["status"] == "landed"
    assert found["landing"]["phase"] == "ended"
    assert not world.worktree.exists()
    assert run_git(world.checkout, "branch", "--list", BRANCH) == ""
    assert world.repo.head_of(BRANCH) is None
    assert (
        run_git(world.repo.origin, "show", "main:README.md")
        == "The README says receive."
    )
    assert (world.checkout / "README.md").read_text() == "The README says receive.\n"
    assert (world.checkout / "NOTES.md").is_file()
    assert [number for number, _ in world.forge.merge_calls] == [1]
    assert len(world.forge.pulls) == 1
    assert run_git(world.checkout, "status", "--porcelain") == ""
    assert world.acts.counted() == ONCE


OWNER_NOTES = "owner-notes"
OWNER_WIP = "owner-wip"


def owner_worktree(world: World) -> tuple[Path, str]:
    """The owner's own linked worktree beside the main checkout, on `owner-wip`, with a
    commit of its own; its path and that commit."""
    path = world.checkout.parent / OWNER_WIP
    run_git(world.checkout, "worktree", "add", "--quiet", "-b", OWNER_WIP, str(path))
    (path / "WIP.md").write_text("the owner's work in progress\n")
    run_git(path, "add", "WIP.md")
    run_git(path, "commit", "--quiet", "--message", "the owner's work in progress")
    return path, run_git(path, "rev-parse", "HEAD")


def branch_at(world: World, branch: str) -> str:
    """The commit of the main checkout's `branch`, or an empty text when it is gone."""
    return run_git(world.checkout, "branch", "--list", "--format=%(objectname)", branch)


def owner_pane(world: World) -> Pane:
    """The owner's own session, a pane of the terminal that he has selected and that runs
    the journey's commands."""
    pane = Pane(id="OWNER", name="editor", workspace="desk", selected=True)
    world.terminal.panes[pane.id] = pane
    world.terminal.caller = pane.id
    return pane


def checkout_now(world: World) -> tuple[str, str]:
    """The main checkout's HEAD and its status."""
    return (
        run_git(world.checkout, "rev-parse", "HEAD"),
        run_git(world.checkout, "status", "--porcelain"),
    )


def kept_his(world: World, owner: Pane, checkout: tuple[str, str]) -> None:
    """At the proposal (C072): the main checkout's HEAD and status are as they were before
    the open, origin has the base and the task's branch only, and the owner's session is
    still the selected one, with no select call of Lem's."""
    assert checkout_now(world) == checkout, "the main checkout moved"
    refs = run_git(
        world.repo.origin, "for-each-ref", "--format=%(refname)", "refs/heads"
    )
    assert set(refs.splitlines()) == {"refs/heads/main", f"refs/heads/{BRANCH}"}
    assert world.terminal.panes[owner.id].selected, "the owner's session lost the focus"
    assert world.terminal.select_calls == []


def test_a_fast_track_task_lands_and_each_step_is_the_due_one(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    wip, wip_commit = owner_worktree(world)
    owner = owner_pane(world)
    checkout = checkout_now(world)
    notes = ""
    for verb, step in JOURNEY:
        if verb is not None or world.task_folder.is_dir():
            assert due(capsys, world) == (verb or "none")
        if verb == "merge" and not notes:
            # At the tip the cleanup deletes the task's branch at, after the rebase.
            run_git(world.checkout, "branch", OWNER_NOTES, BRANCH)
            notes = branch_at(world, OWNER_NOTES)
        envelope = step(capsys, world)
        assert envelope["ok"] is True, envelope
        parses(envelope)
        if step is JOURNEY[0][1]:
            session = command("session", "open", "SLUG", "--why", "new")(capsys, world)
            assert session["ok"] is True, session
            assert len(world.terminal.openings) == 1
        if verb == "start":
            early = command("land", "checks", "SLUG")(capsys, world)["refusal"]
            assert early["code"] == "not-due"
            assert early["fix"] == f"lem land base {SLUG} is the step that is due"
        if verb == "propose":
            kept_his(world, owner, checkout)
            assert envelope["result"]["green"] is True
            assert proposal(capsys, world)["refusal"]["code"] == "not-due"
    assert due(capsys, world) == "done"
    after = command("land", "clean", "SLUG")(capsys, world)
    assert after["ok"] is True
    assert after["result"]["by"] == "session"
    assert after["next"]["do"] == "done"
    main = run_git(world.checkout, "rev-parse", "HEAD")
    assert main == world.repo.head_of("main"), "the main checkout did not follow"
    assert branch_at(world, OWNER_NOTES) == notes, "the owner's branch went"
    assert (wip / "WIP.md").is_file(), "the owner's worktree went"
    assert run_git(wip, "rev-parse", "HEAD") == wip_commit
    assert_landed(world)
    named = world.record()["landing"]["proposed"]["text"]
    assert (world.task_folder / named).read_text().startswith("**Green.**")
    details = world.details().splitlines()
    assert "   - no test: the change keeps behavior; the suite holds it" in details
    assert (
        "- `README.md`: the README has no heading; cheap: a heading changes nothing a "
        "reader of one line needs"
    ) in details


# Each act of the plain path, by its name and its count among the acts of that name; the second
# fetch is `lem land start`'s look at origin.
CUTS = (
    ("worktree_add", 1),
    ("publish:checks", 1),
    ("command", 1),
    ("publish:pr", 1),
    ("write:pushed", 1),
    ("publish:merge", 1),
    ("write:merged", 1),
    ("write:ended", 1),
    ("fetch", 2),
    ("rebase", 1),
    ("push", 1),
    ("open_pull", 1),
    ("comment", 1),
    ("merge", 1),
    ("update_pull", 1),
    ("fast_forward", 1),
    ("worktree_remove", 1),
    ("branch_delete", 1),
    ("delete_ref", 1),
)


@pytest.mark.parametrize("cut", CUTS, ids=[f"{name}-{count}" for name, count in CUTS])
def test_a_cut_after_an_effect_is_due_again_and_does_nothing_twice(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    cut: tuple[str, int],
) -> None:
    world = made(tmp_path, monkeypatch)
    world.acts.cut = cut
    assert len(journey(capsys, world)) == 1
    assert world.acts.cut is None
    assert_landed(world)


def test_a_cut_after_the_checks_ran_runs_them_again_and_lands(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    ran = checks_run.every
    kills = [True]

    def every(context: frame.Context) -> tuple[Outcome, ...]:
        outcomes = ran(context)
        if kills:
            kills.pop()
            raise Killed("checks")
        return outcomes

    monkeypatch.setattr(checks_run, "every", every)
    assert journey(capsys, world) == ["checks"]
    assert_landed(world)
    assert len(list((world.task_folder / "checks").iterdir())) == 2


def upto(capsys: pytest.CaptureFixture[str], world: World, stop: str) -> None:
    """Run the journey up to the first command of the step `stop`."""
    for verb, step in JOURNEY:
        if verb == stop:
            return
        envelope = step(capsys, world)
        assert envelope["ok"] is True, envelope


MERGE = command("land", "merge", "SLUG", "--by", "merger", "--message", SUBJECT)


def test_a_cut_after_the_intent_and_before_the_call_waits_for_the_owner(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge")
    world.acts.cut = ("write:intent", 1)
    with pytest.raises(Killed):
        MERGE(capsys, world)
    capsys.readouterr()
    assert world.record()["landing"]["intent"]["tip"] == world.told["tip"]
    envelope = next_step(capsys, world)
    parses(envelope)
    assert envelope["result"] == {
        "step": "merge",
        "why": "a merge call is on record: it is reconciled first",
        "by": "merger",
        "actor": "session",
    }
    refused = MERGE(capsys, world)["refusal"]
    assert refused["code"] == "intent"
    assert world.forge.merge_calls == []
    assert world.record()["landing"]["intent"] is not None


def lost(monkeypatch: pytest.MonkeyPatch, world: World, *, reached: bool) -> None:
    """The forge's merge call loses its reply once: after the forge merged (an act done, so
    counted), or before the call reached it."""
    merge, lose = world.forge.merge, [True]

    def merged(
        number: int,
        head: str,
        method: MergeMethod,
        text: MergeText,
        *,
        at_call: Callable[[], None],
    ) -> object:
        if lose and not reached:
            lose.pop()
            raise Unanswered("gh", "error connecting to api.github.com")
        made = merge(number, head, method, text, at_call=at_call)
        if lose:
            lose.pop()
            world.acts.done.append("merge")
            raise Unanswered("gh", "read tcp: connection reset by peer")
        return made

    monkeypatch.setattr(world.forge, "merge", merged)


def test_a_lost_reply_after_the_merge_is_reconciled_and_lands_with_one_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge")
    lost(monkeypatch, world, reached=True)
    faulted = MERGE(capsys, world)
    assert (faulted["code"], faulted["ok"]) == (3, False)
    assert world.record()["landing"]["intent"] is not None
    assert due(capsys, world) == "merged"
    assert command("land", "merged", "SLUG")(capsys, world)["ok"] is True
    assert world.record()["landing"].get("intent") is None
    assert len(world.forge.merge_calls) == 1
    assert due(capsys, world) == "clean"
    assert command("land", "clean", "SLUG")(capsys, world)["ok"] is True
    assert_landed(world)


def test_a_lost_reply_before_the_call_keeps_the_intent_and_calls_no_more(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge")
    lost(monkeypatch, world, reached=False)
    assert MERGE(capsys, world)["code"] == 3
    assert MERGE(capsys, world)["refusal"]["code"] == "intent"
    assert world.forge.merge_calls == []
    assert world.forge.pulls[1].state == "open"


def test_githubs_refusal_is_kept_in_its_words_and_waits_for_the_owner(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge")
    world.forge.refuse = "Required status check is expected"
    refused = MERGE(capsys, world)["refusal"]
    assert refused["code"] == "github"
    landing = world.record()["landing"]
    assert landing["refused"]["line"] == "Required status check is expected"
    assert "intent" not in landing or landing["intent"] is None
    envelope = next_step(capsys, world)
    assert (envelope["result"]["step"], envelope["result"]["by"]) == ("merge", "owner")
    assert envelope["next"]["do"] == "wait"
    assert MERGE(capsys, world)["refusal"]["code"] == "github"
    assert len(world.forge.merge_calls) == 1


def test_the_squash_takes_the_reports_subject_and_names_the_task(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge")
    bare = command("land", "merge", "SLUG", "--by", "merger")(capsys, world)
    assert bare["refusal"]["code"] == "message"
    assert world.forge.merge_calls == []
    assert MERGE(capsys, world)["ok"] is True
    said = run_git(world.repo.origin, "log", "-1", "--format=%B", "main")
    assert said.startswith(f"{SUBJECT}\n")
    assert said.rstrip().endswith(f"Lem task: {SLUG}")


def test_a_cut_after_the_pull_requests_edit_adopts_it_and_edits_it_no_more(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "propose")
    world.acts.cut = ("open_pull", 1)
    with pytest.raises(Killed):
        proposal(capsys, world)
    capsys.readouterr()
    # The second proposal adds a decision, which the body holds, so the pull request's edit
    # runs and the cut comes after it.
    world.acts.cut = ("update_pull", 1)
    notes = world.written("notes.md", f"## Decisions\n\n{DECIDED}\n")
    words = ("--title", SUBJECT, "--notes", notes)
    with pytest.raises(Killed):
        command("land", "propose", "SLUG", *words)(capsys, world)
    capsys.readouterr()
    assert command("land", "propose", "SLUG", *words)(capsys, world)["ok"] is True
    assert world.acts.counted()["update_pull"] == 1
    assert world.acts.counted()["open_pull"] == 1
    assert DECIDED in world.forge.bodies[1].splitlines()
    # Criterion 2: the record names the newest try's details, which hold the decision, and
    # no earlier try's file holds it; the merge agent's brief names that newest file.
    newest = world.record()["landing"]["proposed"]["details"]
    tries = sorted(found.name for found in world.task_folder.glob("pr-details-*.md"))
    assert len(tries) == 2
    assert newest in tries
    assert DECIDED in world.details().splitlines()
    earlier = [name for name in tries if name != newest]
    assert all(
        DECIDED not in (world.task_folder / name).read_text() for name in earlier
    )
    shown = brief(capsys, world)
    assert shown["ok"] is True, shown
    facts = brief_facts(world, shown)
    assert facts["files"]["pull_request_details"] == str(world.task_folder / newest)


def test_a_step_lock_of_a_process_that_died_is_free_and_of_one_alive_is_held(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "checks")
    state = world.checkout / ".lem" / "state"
    holder = subprocess.Popen(
        [sys.executable, "-I", "-B", "-c", HOLDER, str(state), SLUG],
        stdout=subprocess.PIPE,
        text=True,
    )
    assert holder.stdout is not None
    assert holder.stdout.readline().strip() == "held"
    held = command("land", "checks", "SLUG")(capsys, world)["refusal"]
    assert held["code"] == "step-held"
    holder.send_signal(signal.SIGKILL)
    holder.wait(timeout=30)
    assert command("land", "checks", "SLUG")(capsys, world)["ok"] is True


# A process that holds a task's step lock until it is killed.
HOLDER = """
import sys, time
from datetime import UTC, datetime
from pathlib import Path
from lem.store import steps
with steps.step(Path(sys.argv[1]), sys.argv[2], "checks", datetime.now(UTC).replace(microsecond=0)):
    print("held", flush=True)
    time.sleep(120)
"""


def test_a_protected_base_takes_no_merge_and_the_forge_gets_no_call(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "merge")
    settings = world.checkout / ".lem" / "settings.toml"
    guarded = settings.read_text().replace(
        'history = "squash"', 'history = "squash"\nprotected = ["main"]'
    )
    settings.write_text(guarded)
    refused = MERGE(capsys, world)["refusal"]
    assert refused["code"] == "protected"
    assert world.forge.merge_calls == []


def test_a_careful_small_task_is_not_green_and_the_merge_agent_does_not_merge_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    careful = command(
        "task",
        "read",
        "SLUG",
        "--type",
        "docs",
        "--why",
        "a word",
        "--track",
        "small",
        "--then",
        "fast",
        "--careful",
        "a customer is charged",
    )
    full = {**REVIEW, "kind": "full", "left_out": []}
    for verb, step in JOURNEY:
        if verb == "merge":
            break
        run = careful if step is JOURNEY[1][1] else step
        if step is review:
            said = {
                **full,
                "attempt": int(world.told["attempt"]),
                "tip": world.told["tip"],
            }
            record = world.written("review.json", said)
            run = command("land", "read", "SLUG", "--record", record)
        if step is proposal:
            # a careful request's notes say whether it holds a migration
            notes = world.written("notes.md", "none\n\n## Migration\n\nnone\n")
            run = command(
                "land", "propose", "SLUG", "--title", SUBJECT, "--notes", notes
            )
        envelope = run(capsys, world)
        assert envelope["ok"] is True, envelope
    proposed = world.record()["landing"]["proposed"]
    assert proposed["green"] is False
    assert proposed["reasons"][0].startswith(
        "careful on the fast track (a customer is charged): it took the fast track"
    )
    assert next_step(capsys, world)["next"]["do"] == "wait"
    assert MERGE(capsys, world)["refusal"]["code"] == "merger-rule"
    assert world.forge.merge_calls == []


def snapshot(folder: Path) -> dict[str, tuple[bytes, int]]:
    """Every file under `folder`, with its bytes and its time of change."""
    return {
        str(path): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


# Each command an agent runs on a task of the fast track, the landing's steps among them.
EVERY = (
    ("task", "open", "SLUG", "--ask", "the README says recieve"),
    ("task", "worktree", "SLUG"),
    ("land", "next", "SLUG"),
    ("land", "start", "SLUG"),
    ("land", "base", "SLUG"),
    ("land", "checks", "SLUG"),
    ("land", "read", "SLUG"),
    ("land", "file", "SLUG"),
    ("land", "propose", "SLUG", "--title", "docs: receive", "--notes", "notes.md"),
    ("land", "merge-review", "SLUG"),
    ("land", "merge", "SLUG", "--by", "merger"),
    ("land", "merged", "SLUG"),
    ("land", "clean", "SLUG"),
)


@pytest.mark.parametrize("argv", EVERY, ids=[" ".join(argv[:2]) for argv in EVERY])
def test_a_workspace_with_the_state_of_lem_0_3_is_refused_before_any_act(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    argv: tuple[str, ...],
) -> None:
    world = made(tmp_path, monkeypatch)
    state = world.checkout / ".lem" / "state"
    state.mkdir(parents=True)
    (state / ".gitignore").write_text("*\n")
    (state / "events.jsonl").write_text(
        '{"event": "task.open", "task": "an-old-task"}\n'
    )
    before = snapshot(world.repo.origin.parent)
    refused = command(*argv)(capsys, world)
    assert (refused["code"], refused["refusal"]["code"]) == (1, "old-state")
    assert world.acts.done == []
    assert world.forge.pulls == {}
    assert snapshot(world.repo.origin.parent) == before
