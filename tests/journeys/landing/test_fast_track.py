"""A fast-track repair with a criterion's test, with or without a builder's backlog item: the
landing checks its criterion once, and it lands."""

import shlex
from typing import TYPE_CHECKING

import msgspec
import pytest

from fakes.repo import run_git, write
from journeys.landing.test_review import brief as review_brief
from journeys.landing.test_review import recorded
from journeys.test_skeleton import (
    SETTINGS,
    SLUG,
    explained,
    lem,
    made,
    reply,
)
from journeys.test_skeleton import (
    brief as merge_brief,
)
from lem.app.landing import checks_run
from lem.model.landing import green_proof
from lem.records.red import Red

if TYPE_CHECKING:
    from pathlib import Path

    from journeys.test_skeleton import World
    from lem.app.landing.frame import Context

TITLE = "fix(report): the date column never wraps"
CRITERION = "The date column of the report never wraps: 2026-11-17 stays on one line."
TEST = "tests/date-nowrap.sh"
# What the test prints on the branch, where report.css holds the rule.
NOWRAP = "td { white-space: nowrap; }\n"
ITEM_TITLE = "a range over two months repeats the year"
ITEM = "docs/backlog/a-range-over-two-months-repeats-the-year.md"
ITEM_BODY = (
    "---\nworth: later\nwhere: report.css\nadded: 2026-11-17\n---\n"
    f"# {ITEM_TITLE}\n\n"
    'The range 28 Feb to 3 Mar 2026 reads "28 Feb 2026 - 3 Mar 2026"; '
    "a noqa in a note is no mark.\n\n"
    f"Seen outside the change by the builder of task {SLUG} (2026-11-17); "
    "the base commit has it.\n"
).encode()


def call(
    capsys: pytest.CaptureFixture[str], world: World, noun: str, verb: str, *words: str
) -> dict:
    envelope = lem(capsys, world.checkout, noun, verb, SLUG, *words)
    assert envelope["ok"] is True, envelope
    return envelope["result"]


def commit(world: World, subject: str, files: dict[str, bytes | None]) -> None:
    write(world.worktree, files)
    run_git(world.worktree, "add", "--all")
    run_git(world.worktree, "commit", "--quiet", "--message", subject)


def built(
    capsys: pytest.CaptureFixture[str], world: World, runs: Path, *, with_item: bool
) -> None:
    settings = SETTINGS.replace(
        b'["grep -q receive README.md", "test -f README.md"]', b'["true"]'
    )
    world.repo.outside_commit("main", {".lem/settings.toml": settings})
    run_git(world.checkout, "pull", "--quiet", "--ff-only", "origin", "main")
    call(
        capsys,
        world,
        "task",
        "open",
        "--ask",
        "The date column of the report must never wrap.",
    )
    call(
        capsys,
        world,
        "task",
        "read",
        "--type",
        "fix",
        "--why",
        "the date wraps",
        "--track",
        "small",
        "--then",
        "fast",
    )
    criteria = world.task_folder / "criteria.md"
    text = f"## Acceptance criteria\n\nSize: small, because the ask is one sentence.\n\n1. {CRITERION}\n"
    criteria.write_text(text)
    call(capsys, world, "criteria", "approve", "--small")
    call(capsys, world, "task", "worktree")
    call(capsys, world, "task", "move", "building", "--line", "one builder")
    script = (
        f"if test -f {shlex.quote(ITEM)}; then echo 'ran with item'; else echo ran; fi"
        f" >> {shlex.quote(str(runs))}\ngrep nowrap report.css\n"
    )
    commit(
        world,
        "test(report): check the date column",
        {TEST: script.encode()},
    )
    criteria.write_text(f"{text}   - test: `sh {TEST}` in `{TEST}`\n")
    call(capsys, world, "criteria", "record", "--protect")
    accepted = world.record()["task"]["criteria"]["protected"]
    assert accepted["paths"] == [TEST]
    commit(world, "test: replace the proof with a skip", {TEST: b"exit 0\\n"})
    refused = lem(capsys, world.checkout, "criteria", "record", SLUG, "--protect")
    assert refused["refusal"]["code"] == "test-changed"
    commit(world, "test: restore the proof", {TEST: script.encode()})
    commit(world, TITLE, {"report.css": NOWRAP.encode()})
    call(capsys, world, "criteria", "record")
    if with_item:
        commit(
            world,
            "docs(backlog): what the builder saw outside the change",
            {ITEM: ITEM_BODY},
        )
    call(capsys, world, "task", "move", "ready", "--line", "built")


def span_marks(world: World) -> list[tuple[str, str]]:
    return [
        (entry["name"], entry["edge"])
        for entry in world.record()["journal"]
        if entry["kind"] == "span"
    ]


def assert_landed_tree(origin: Path, *, with_item: bool) -> None:
    plans = run_git(origin, "ls-tree", "-r", "--name-only", "main", "--", "docs/plans")
    assert plans == ""
    assert run_git(origin, "show", "main:report.css") == "td { white-space: nowrap; }"
    if with_item:
        assert run_git(origin, "show", f"main:{ITEM}") == ITEM_BODY.decode().rstrip()


def assert_told_the_proof(world: World, inputs: dict) -> None:
    """The review is told of the criterion's test as it ran: its command, its files, which of
    them the branch changed, its exit on the base, the files of what it printed on the base and
    on the branch, and the digest of that evidence, which its verdict gives back."""
    red = msgspec.convert(world.record()["task"]["criteria"]["red"], Red)
    [ran] = red.tests
    assert ran.base_output is not None
    assert ran.branch_output is not None
    branch_file = world.task_folder / ran.branch_output
    assert branch_file.read_text() == NOWRAP
    assert inputs["proof"] == [
        {
            "criterion": 1,
            "command": f"sh {TEST}",
            "files": [TEST],
            "on_base": 2,
            "printed": str(world.task_folder / ran.base_output),
            "branch_printed": str(branch_file),
            "evidence": green_proof.evidence(ran),
        }
    ]
    assert inputs["overlaid"] == [TEST]


def assert_told_the_text(world: World, number: int, *, with_item: bool) -> None:
    """The pull request's body on the forge, and the details the record's proposal names
    beside it, where the criterion, its test's line and the item are, and no polish."""
    body = world.forge.bodies[number].splitlines()
    details = world.details().splitlines()
    if with_item:
        heading = details.index("## Filed in the backlog")
        assert details[heading + 2] == f"- `{ITEM}`: {ITEM_TITLE}"
    else:
        # The clean task's limit in main:tests/lem-land-small.sh, now of the part before the
        # first fold, which the owner reads first (criterion 5 of the plan of 2026-12-07).
        first_fold = next(
            at for at, line in enumerate(body) if line.startswith("<details>")
        )
        assert first_fold <= 20, body[:first_fold]
    assert f"1. {CRITERION}" in details
    assert (
        f"   - `sh {TEST}`: passes on the branch, fails on the base commit" in details
    )
    assert not any("polish" in line for line in body)
    assert not any(line.startswith("- the polish pass") for line in details)


@pytest.mark.parametrize("with_item", [False, True], ids=["clean", "with-item"])
def test_the_fast_track_checks_its_criterion_once_and_lands(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *,
    with_item: bool,
) -> None:
    world = made(tmp_path, monkeypatch)
    runs = tmp_path / "criterion-runs"
    built(capsys, world, runs, with_item=with_item)
    call(capsys, world, "land", "start")
    call(capsys, world, "land", "base")
    assert call(capsys, world, "land", "next")["step"] == "checks"
    refused = lem(capsys, world.checkout, "land", "polish", SLUG)["refusal"]
    assert refused["code"] == "not-due"
    assert f"lem land checks {SLUG}" in refused["fix"]

    ran = checks_run.output_of

    def with_start(context: Context, command: str) -> tuple[int, bytes]:
        assert span_marks(world) == [("checks", "start")]
        return ran(context, command)

    monkeypatch.setattr(checks_run, "output_of", with_start)
    checked = call(capsys, world, "land", "checks")
    assert checked["outcome"] == "passed"
    assert checked["tip"] == run_git(world.worktree, "rev-parse", "HEAD")
    assert [line["command"] for line in checked["outcomes"]] == ["true"]
    assert [
        (one["red_on_base"], one["green_on_tip"]) for one in checked["criteria"]
    ] == [(True, True)]
    red = world.record()["task"]["criteria"]["red"]
    assert red["run_without"] == ([ITEM, "report.css"] if with_item else ["report.css"])

    for _ in range(2):
        read = review_brief(capsys, world, "--draft")["result"]
        assert len(world.forge.pulls) == 1
        assert world.forge.pulls[1].draft is True
        assert read["brief"]["draft"] == world.forge.url(1)
        assert (read["attempt"], read["floor"], read["tip"]) == (
            1,
            "read",
            checked["tip"],
        )
        assert_told_the_proof(world, read["brief"]["inputs"])
        assert [
            mark["job"]
            for mark in world.record()["journal"]
            if mark["kind"] == "span"
            and (mark["name"], mark["edge"]) == ("review", "start")
        ] == ["attempt 1"]
    evidence = (
        None if with_item else "Verified: 1. report.css:1 The date stays on one line."
    )
    assert (
        recorded(capsys, world, draft=world.forge.url(1), verified=evidence)["ok"]
        is True
    )
    assert span_marks(world) == [
        ("checks", "start"),
        ("checks", "end"),
        ("review", "start"),
        ("review", "end"),
    ]

    assert explained(capsys, world)["ok"] is True
    notes = world.written("notes.md", "none\n")
    proposed = call(
        capsys, world, "land", "propose", "--title", TITLE, "--notes", notes
    )
    assert proposed["green"] is True
    pull = proposed["pull"]
    assert pull["url"] == world.forge.url(pull["number"])
    assert_told_the_text(world, pull["number"], with_item=with_item)

    assert world.forge.pulls[1].draft is False
    if with_item:
        assert merge_brief(capsys, world)["ok"] is True
        assert reply(capsys, world)["ok"] is True
    else:
        assert call(capsys, world, "land", "next")["step"] == "merge"
        assert world.record()["landing"]["reads"][0]["why"] == evidence
    call(capsys, world, "land", "merge", "--by", "merger", "--message", TITLE)
    call(capsys, world, "land", "merged")
    assert world.record()["task"]["status"] == "landed"
    assert world.forge.merge_calls == [(pull["number"], checked["tip"])]
    assert_landed_tree(world.repo.origin, with_item=with_item)
    assert runs.read_text().splitlines() == [
        "ran with item" if with_item else "ran",
        "ran",
    ]  # A single trial on each side.
