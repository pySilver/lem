"""The review and the filing on a real repository and `LocalForge` (`landing.md` C rows 5 and
6, D filing, E "Fast track turns careful", F `read --record` and `file`), with the commands an
agent runs, through the tree in this process, as the walking skeleton runs them
(`tests/journeys/test_skeleton.py`, whose world and journey this reuses).

Jev is the `FakeJudge` of the skeleton's ports: nothing is sent, and no key of the environment
is read.
"""

import json
from typing import TYPE_CHECKING, Any, cast

import pytest

from fakes.repo import run_git
from journeys.landing.test_review_stop import he_typed
from journeys.test_skeleton import (
    JOURNEY,
    REVIEW,
    SLUG,
    SUBJECT,
    World,
    command,
    explained,
    lem,
    made,
    next_step,
    proposal,
    proven,
    under,
)
from lem.app import wiring
from lem.app.landing import changes, filing_commits
from lem.ports.judge import Score
from lem.ports.place import Place
from lem.records.landing.start import Resolution
from lem.store import tasks

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from fakes.outside import FakeJudge
    from lem.app.landing.frame import Context
    from lem.model.landing.filing_place import Write
    from lem.records.record import Record

type Envelope = dict[str, Any]
OVER = {
    "where": "README.md",
    "title": "the README names no licence",
    "what": "README.md ends after one sentence; a reader finds no licence",
    "bar": "over",
}
# A must-fix of the change, as the record lists it under `must`.
MUST = {
    "where": "README.md",
    "title": "the README still says recieve",
    "what": "README.md says recieve after the fix of its one word",
}
HELD = "docs/backlog/the-readme-names-no-licence.md"
HELD_TEXT = (
    "---\nworth: later\nwhere: README.md\nadded: 2026-11-20\n---\n"
    "# the README names no licence\n\nREADME.md ends after one sentence; a reader finds no "
    "licence\n"
)


def judge_of(world: World) -> FakeJudge:
    """The Jev of the test's ports."""
    place = Place(checkout=world.checkout, home=world.folder / "home", environ={})
    return cast("FakeJudge", wiring.bound(place).judge)


def upto_review(
    capsys: pytest.CaptureFixture[str], world: World, *, base: dict | None = None
) -> None:
    """The skeleton's journey up to the review, with `base` committed on origin's base by a
    teammate (the landing rebases onto it)."""
    for verb, step in JOURNEY:
        if verb == "read":
            return
        envelope = step(capsys, world)
        if verb is None and base and step.__name__ == "teammate":
            world.repo.outside_commit(
                "main", {path: text.encode() for path, text in base.items()}
            )
        assert envelope["ok"] is True, envelope


def brief(capsys: pytest.CaptureFixture[str], world: World, *options: str) -> Envelope:
    """`lem land read SLUG`: the brief; its attempt and tip go to the record."""
    envelope = lem(capsys, world.checkout, "land", "read", SLUG, *options)
    assert envelope["ok"] is True, envelope
    world.told.update(
        tip=envelope["result"]["tip"],
        attempt=str(envelope["result"]["attempt"]),
        proof=json.dumps(proven(envelope["result"]["brief"])),
    )
    return envelope


def recorded(
    capsys: pytest.CaptureFixture[str], world: World, **fields: object
) -> Envelope:
    """The review agent's record of the attempt and tip the brief named, with `fields` over
    the skeleton's, written in the task's folder as `prompts/review.md` says, and taken by its
    path there."""
    said = {
        **REVIEW,
        "outside": [],
        "attempt": int(world.told["attempt"]),
        "tip": world.told["tip"],
        "proof": json.loads(world.told.get("proof", "[]")),
        **fields,
    }
    name = f"reviews/review-{world.told['attempt']}.json"
    (world.task_folder / name).parent.mkdir(exist_ok=True)
    (world.task_folder / name).write_text(json.dumps(said))
    return lem(capsys, world.checkout, "land", "read", SLUG, "--record", name)


def reviewed(
    capsys: pytest.CaptureFixture[str], world: World, **fields: object
) -> Envelope:
    brief(capsys, world)
    envelope = recorded(capsys, world, **fields)
    assert envelope["ok"] is True, envelope
    return envelope


def file_step(*words: str) -> Callable[[pytest.CaptureFixture[str], World], Envelope]:
    return command("land", "file", "SLUG", *words)


def commits_of(world: World) -> list[str]:
    """The subjects of the commits after the tip the review read."""
    since = f"{world.told['tip']}..HEAD"
    return run_git(world.worktree, "log", "--format=%s", since).splitlines()


def test_a_review_that_calls_the_fast_track_careful_gets_the_full_set_and_a_person_s_merge(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    brief(capsys, world)
    why = "README.md is the page a customer reads before paying"
    refused = recorded(capsys, world, careful=True, careful_why=why)["refusal"]
    assert refused["code"] == "careful-not-full"
    full = {"kind": "full", "careful": True, "careful_why": why, "left_out": []}
    assert recorded(capsys, world, **full)["ok"] is True
    journal = world.record()["journal"]
    assert [entry["why"] for entry in journal if entry["kind"] == "careful-missed"] == [
        why
    ]
    # a careful request's notes say whether it holds a migration
    notes = world.written("notes.md", "none\n\n## Migration\n\nnone\n")
    words = ("--title", SUBJECT, "--notes", notes)
    assert explained(capsys, world)["ok"] is True
    proposed = command("land", "propose", "SLUG", *words)(capsys, world)
    assert proposed["result"]["green"] is False
    careful_on_fast = f"careful on the fast track (the review says so: {why})"
    assert any(one.startswith(careful_on_fast) for one in proposed["result"]["reasons"])
    assert world.record()["landing"]["proposed"]["who_acts"] == "owner"
    merge = command("land", "merge", "SLUG", "--by", "merger", "--message", SUBJECT)
    assert merge(capsys, world)["ok"] is False
    assert world.forge.merge_calls == []


def test_an_edit_of_lem_s_own_settings_gets_the_full_set_whatever_the_shape_says(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    settings = world.worktree / ".lem" / "settings.toml"
    settings.write_text(
        settings.read_text().replace('land = "agent"', 'land = "owner"')
    )
    run_git(
        world.worktree,
        "commit",
        "--quiet",
        "--all",
        "--message",
        "chore: the owner lands",
    )
    assert command("land", "checks", "SLUG")(capsys, world)["ok"] is True
    told = brief(capsys, world)["result"]
    assert told["floor"] == "full"
    assert "the change edits [branch] of .lem/settings.toml" in told["floor_why"]
    assert recorded(capsys, world)["refusal"]["code"] == "under-floor"
    full = {"kind": "full", "left_out": [], "careful": False}
    assert recorded(capsys, world, **full)["ok"] is True
    assert world.record()["landing"]["reviews"][-1]["floor"] == "full"
    assert next_step(capsys, world)["result"]["step"] == "explainer"


def test_a_worktree_with_a_change_nobody_committed_takes_no_filing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    reviewed(capsys, world, outside=[OVER])
    (world.worktree / "scratch.txt").write_text("left behind\n")
    refused = file_step()(capsys, world)["refusal"]
    assert (refused["code"], refused["fix"]) == (
        "not-due",
        f"lem land start {SLUG} is the step that is due",
    )
    assert commits_of(world) == []


# The cases of the review round of 2026-11-25 (Astra's findings, each failed before its fix).


def changed(
    capsys: pytest.CaptureFixture[str],
    world: World,
    files: dict[str, str],
    subject: str,
) -> None:
    """A builder's commit of `files` in the worktree, and the checks on it."""
    for path, text in files.items():
        target = world.worktree / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text)
    run_git(world.worktree, "add", "--all")
    run_git(world.worktree, "commit", "--quiet", "--message", subject)
    assert command("land", "checks", "SLUG")(capsys, world)["ok"] is True


def written_into_record(world: World, change: Callable[[Record], Record]) -> None:
    """A change of the task's record, as another step's command writes it."""
    state = world.checkout / ".lem" / "state"
    found = tasks.read(state, SLUG)
    tasks.update(state, SLUG, change, found.revision)


QUIET = {
    "answered": [],
    "silent": [{"name": "the review agent", "why": "it ended with no files"}],
    "ran": [],
    "careful": None,
    "careful_why": None,
}


def test_a_tip_that_two_silent_reads_left_unread_is_not_green_and_no_agent_merges_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    reviewed(capsys, world)
    changed(
        capsys, world, {"README.md": "The README says receive, twice.\n"}, "docs: twice"
    )
    reviewed(capsys, world, **QUIET)
    reviewed(capsys, world, **QUIET)
    assert next_step(capsys, world)["result"]["step"] == "explainer"
    assert explained(capsys, world)["ok"] is True
    proposed = proposal(capsys, world)["result"]
    assert proposed["green"] is False
    assert any(one.startswith("not reviewed") for one in proposed["reasons"])
    assert world.record()["landing"]["proposed"]["who_acts"] == "owner"


def test_a_resolution_after_a_must_fix_is_reviewed_whole(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    reviewed(capsys, world, must_fix=1, must=[MUST])
    before = world.told["tip"]
    changed(
        capsys, world, {"NOTES.md": "resolved\n"}, "fix: the conflict and the must-fix"
    )
    after = run_git(world.worktree, "rev-parse", "HEAD")
    resolution = Resolution(
        files=("NOTES.md",), before=before, after=after, base=before
    )
    written_into_record(
        world, lambda found: changes.landing(found, resolution=resolution)
    )
    told = brief(capsys, world)["result"]
    assert (told["floor"], told["brief"].get("resolution")) == ("round", None)


def test_the_owner_s_careful_word_during_the_landing_asks_for_the_full_set(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    reviewed(capsys, world)
    assert next_step(capsys, world)["result"]["step"] == "explainer"
    correction = command(
        "decisions",
        "log",
        "SLUG",
        "--by",
        "owner",
        "--what",
        "whether the task is careful",
        "--chose",
        "careful until its merge",
        "--why",
        "the README is what a customer reads",
        # his word for it, typed in the task's session (criterion 9 of
        # docs/plans/2026-12-11-owner-word-and-builder-reach-held-in-code.md)
        *he_typed(world, monkeypatch, "Keep it careful until its merge."),
    )
    assert correction(capsys, world)["ok"] is True
    assert world.record()["task"]["owner_careful"]
    assert next_step(capsys, world)["result"]["step"] == "read"
    told = brief(capsys, world)["result"]
    assert (told["floor"], told["brief"]["floor_why"]) == (
        "full",
        "the request is careful: the owner says so",
    )
    assert recorded(capsys, world)["refusal"]["code"] == "under-floor"


def test_an_edit_of_the_settings_file_s_mode_alone_gets_the_full_set(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    run_git(world.worktree, "update-index", "--chmod=+x", ".lem/settings.toml")
    run_git(world.worktree, "commit", "--quiet", "--message", "chore: the settings run")
    run_git(world.worktree, "checkout", "--quiet", "--", ".lem/settings.toml")
    assert command("land", "checks", "SLUG")(capsys, world)["ok"] is True
    assert brief(capsys, world)["result"]["floor"] == "full"


def test_jev_and_the_topics_are_the_base_branch_s_when_the_main_checkout_is_on_another(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world, base={HELD: HELD_TEXT})
    settings = world.checkout / ".lem" / "settings.toml"
    plain = settings.read_text()
    settings.write_text(
        plain
        + '\n[flow]\ntopics = ["a customer is charged"]\n\n[jev]\nfindings = false\n'
    )
    run_git(world.checkout, "commit", "--quiet", "--all", "--message", "chore: no Jev")
    run_git(world.checkout, "checkout", "--quiet", "-b", "elsewhere")
    settings.write_text(plain)
    run_git(
        world.checkout, "commit", "--quiet", "--all", "--message", "chore: Jev again"
    )
    judge = judge_of(world)
    judge.same["no licence"] = (Score(score=0.9, path=HELD),)
    what = tmp_path / "run.txt"
    what.write_text(OVER["what"])
    words = ("--where", "README.md", "--title", "no licence", "--what", str(what))
    told = lem(capsys, world.checkout, "land", "alike", SLUG, *words)["result"]
    assert told["jev"] == "Jev: not asked (off in the settings)"
    assert judge.asked == []
    topics = brief(capsys, world)["result"]["brief"]["inputs"]["topics"]
    assert topics == ["a customer is charged"]


def test_filing_keeps_dispositions_and_leaves_checks_due_after_a_code_commit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    reviewed(capsys, world, outside=[OVER])
    checked = world.record()["landing"]["checked"]["tip"]
    commit = filing_commits.commit_round

    def intervened(
        context: Context,
        writes: tuple[Write, ...],
        number: int,
        words: filing_commits.Words,
    ) -> None:
        (world.worktree / "login.py").write_text("enabled = False\n", encoding="utf-8")
        run_git(world.worktree, "add", "--", "login.py")
        run_git(world.worktree, "commit", "--quiet", "--message", "change login")
        commit(context, writes, number, words)

    monkeypatch.setattr(filing_commits, "commit_round", intervened)
    assert file_step()(capsys, world)["ok"] is True
    kept = world.record()["landing"]
    assert kept["checked"]["tip"] == checked
    assert kept["filed"][0]["path"] == HELD
    assert next_step(capsys, world)["result"]["step"] == "checks"
    assert command("land", "checks", "SLUG")(capsys, world)["ok"] is True
    assert next_step(capsys, world)["result"]["step"] == "read"


# The cases of docs/plans/2026-12-13-under-bar-defects-get-no-file.md: a defect under the bar is
# a line with its reason and Jev's word, and no item.

# The defect of criterion 1, which the review calls under the bar.
TOOLTIP = {
    "where": "src/lem/board/views/head.py:title",
    "title": "the tooltip repeats the column name",
    "what": "the tooltip of a column says the column's name a second time",
    "bar": "under",
    "why": "only a reader of the board's HTML meets it",
}
SEEN = "## Seen, not filed"
# The builder's line of criterion 4, in the one form of a defect under the bar, and its
# finding as Jev reads it (the text before `under:`).
BADGE = (
    "- `src/lem/board/views/panel.py:badge`: the badge has no title; under: only a screen "
    "reader meets it"
)
BADGE_READ = "`src/lem/board/views/panel.py:badge`: the badge has no title"


def jev_off(world: World) -> None:
    """Jev turned off in the settings of the base branch, which `file` reads."""
    settings = world.checkout / ".lem" / "settings.toml"
    settings.write_text(settings.read_text() + "\n[jev]\nfindings = false\n")
    run_git(world.checkout, "commit", "--quiet", "--all", "--message", "chore: no Jev")


def seen_in(world: World) -> list[str]:
    """The lines under "Seen, not filed" of the pull request's details; none when the
    details have no such part."""
    details = world.details()
    if SEEN not in details.splitlines():
        return []
    return [line for line in under(details, SEEN) if line.strip()]


def filed(world: World, capsys: pytest.CaptureFixture[str]) -> list[str]:
    """`file` on the review's `TOOLTIP`, and the subjects of the commits after the tip the
    review read."""
    reviewed(capsys, world, outside=[TOOLTIP])
    assert file_step()(capsys, world)["ok"] is True
    return commits_of(world)


def proposed(world: World, capsys: pytest.CaptureFixture[str]) -> list[str]:
    """The pull request, and the lines under "Seen, not filed" of its details."""
    assert explained(capsys, world)["ok"] is True
    assert proposal(capsys, world)["ok"] is True
    return seen_in(world)


def test_a_defect_under_the_bar_jev_reads_under_it_gets_no_file_and_a_line_with_its_score(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    judge_of(world).over[TOOLTIP["title"]] = 0.31
    assert filed(world, capsys) == []
    assert list(world.worktree.glob("docs/backlog/*.md")) == []
    (place,) = world.record()["landing"]["filed"]
    assert (place["disposition"], place.get("path")) == ("seen", None)
    (line,) = proposed(world, capsys)
    assert f"`{TOOLTIP['where']}`" in line
    assert f"under: {TOOLTIP['why']}" in line
    assert line.endswith("; Jev: 0.31")


def test_a_defect_under_the_bar_with_jev_off_gets_no_file_and_a_line_that_says_why(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    jev_off(world)
    assert filed(world, capsys) == []
    assert list(world.worktree.glob("docs/backlog/*.md")) == []
    (line,) = proposed(world, capsys)
    assert f"`{TOOLTIP['where']}`" in line
    assert line.endswith("; Jev: not asked (off in the settings)")


def test_a_line_of_the_report_jev_reads_over_the_bar_stops_the_read_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    judge = judge_of(world)
    judge.over[BADGE_READ] = 0.82
    report = f"# The fast track's report\n\n{SEEN}\n\n{BADGE}\n"
    (world.task_folder / "report.md").write_text(report)
    stopped = lem(capsys, world.checkout, "land", "read", SLUG)
    assert stopped["ok"] is False
    assert stopped["refusal"]["code"] == "jev-over"
    assert "0.82" in stopped["refusal"]["why"]
    brief(capsys, world)
    assert recorded(capsys, world)["ok"] is True
    assert explained(capsys, world)["ok"] is True
    notes = world.written("notes.md", f"none\n\n{SEEN}\n\n{BADGE}\n")
    words = ("--title", SUBJECT, "--notes", notes)
    assert command("land", "propose", "SLUG", *words)(capsys, world)["ok"] is True
    assert [one.title for one in judge.asked].count(BADGE_READ) == 1


# The cases of docs/plans/2026-12-14-no-worth-no-files-are-left.md: a should of the change whose
# item a builder removed stops the pull request until the session records why, with
# `lem land file --fixed` (criterion 2) or `--seen` (criterion 3), and neither writes a file.

# The should of the change that the review calls over the bar, filed as an item.
SHOULD = {
    "where": "README.md",
    "title": "the README says recieve twice",
    "what": "README.md still says recieve in its second sentence",
    "bar": "over",
    "why": "a customer reads the README before paying",
}
# The owner's reason that the should is under the bar, as the session records it.
UNDER = "the owner: under the bar, since the README's second sentence is gone in this change"


def removed(world: World, path: str) -> str:
    """A builder's commit that removes the item `path` and nothing else; its sha."""
    run_git(world.worktree, "rm", "--quiet", "--", path)
    run_git(world.worktree, "commit", "--quiet", "--message", "docs(backlog): fixed")
    return run_git(world.worktree, "rev-parse", "HEAD")


@pytest.mark.parametrize("word", ["fixed", "seen"])
def test_a_should_whose_item_left_stops_the_proposal_until_its_fix_or_his_reason_is_recorded(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    word: str,
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    reviewed(capsys, world, should=1, should_items=[SHOULD])
    assert file_step()(capsys, world)["ok"] is True
    (place,) = world.record()["landing"]["filed"]
    finding, item = place["finding"], place["path"]
    assert (place["disposition"], (world.worktree / item).is_file()) == ("item", True)
    fix = "The README says receive.\nIt says receive again.\n"
    changed(capsys, world, {"README.md": fix}, "docs: receive in the second sentence")
    fixed = run_git(world.worktree, "rev-parse", "HEAD")
    gone = removed(world, item)
    assert command("land", "checks", "SLUG")(capsys, world)["ok"] is True
    reviewed(capsys, world)
    assert explained(capsys, world)["ok"] is True
    refused = proposal(capsys, world)["refusal"]
    named = f"--fixed {finding}=" if word == "fixed" else f"--seen {finding} --why"
    assert (refused["code"], named in refused["fix"]) == ("item-gone", True)
    if word == "fixed":
        wrong = file_step("--fixed", f"{finding}={gone}")(capsys, world)["refusal"]
        assert wrong["code"] == "fixed"
        words = ("--fixed", f"{finding}={fixed}")
        ending = f"; fixed in this change by {fixed[:9]}"
    else:
        words = ("--seen", finding, "--why", UNDER)
        ending = f"; under: {UNDER}"
    assert file_step(*words)(capsys, world)["ok"] is True
    assert list(world.worktree.glob("docs/backlog/*.md")) == []
    assert proposal(capsys, world)["ok"] is True
    (line,) = seen_in(world)
    assert line.startswith(f"- `{SHOULD['where']}`")
    assert line.endswith(ending)
