"""The review and the filing on a real repository and `LocalForge` (`landing.md` C rows 5 and
6, D filing, E "Fast track turns careful", F `read --record` and `file`), with the commands an
agent runs, through the tree in this process, as the walking skeleton runs them
(`tests/journeys/test_skeleton.py`, whose world and journey this reuses).

Jev is the `FakeJudge` of the skeleton's ports: nothing is sent, and no key of the environment
is read.
"""

import json
from typing import TYPE_CHECKING, Any, cast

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
    upto,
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

    import pytest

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
UNDER = {
    "where": "NOTES.md",
    "title": "the notes have no date",
    "what": "NOTES.md says a teammate's note with no day",
    "bar": "under",
    "why": "nobody reads the notes by their day",
}
CHEAP = {
    "where": "README.md",
    "title": "the README has no heading",
    "what": "README.md starts with a sentence",
    "bar": "cheap",
    "why": "a heading changes nothing a reader of one line needs",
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


def brief(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """`lem land read SLUG`: the brief; its attempt and tip go to the record."""
    envelope = lem(capsys, world.checkout, "land", "read", SLUG)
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


def landed_from_propose(capsys: pytest.CaptureFixture[str], world: World) -> None:
    """The rest of the skeleton's journey, from the proposal to the cleanup."""
    rest = [
        step
        for verb, step in JOURNEY
        if verb in {"explainer", "propose", "merge-review", "merge", "merged", "clean"}
    ]
    for step in rest:
        envelope = step(capsys, world)
        assert envelope["ok"] is True, envelope
    assert world.record()["task"]["status"] == "landed"


def file_step(*words: str) -> Callable[[pytest.CaptureFixture[str], World], Envelope]:
    return command("land", "file", "SLUG", *words)


def commits_of(world: World) -> list[str]:
    """The subjects of the commits after the tip the review read."""
    since = f"{world.told['tip']}..HEAD"
    return run_git(world.worktree, "log", "--format=%s", since).splitlines()


def test_with_no_defect_outside_the_change_file_is_not_due_and_next_names_propose(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    envelope = reviewed(capsys, world)
    assert envelope["next"]["command"] == f"lem land explainer {SLUG}"
    assert next_step(capsys, world)["result"]["step"] == "explainer"
    refused = file_step()(capsys, world)["refusal"]
    assert (refused["code"], refused["fix"]) == (
        "not-due",
        f"lem land explainer {SLUG} is the step that is due",
    )
    assert world.record()["task"]["spans"][0]["end"] is not None


def test_defects_over_and_under_the_bar_are_items_in_one_commit_and_the_request_lands(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    envelope = reviewed(capsys, world, outside=[OVER, UNDER, CHEAP])
    assert envelope["result"]["to_file"] == ["r1.1", "r1.2", "r1.3"]
    assert next_step(capsys, world)["result"]["step"] == "file"
    filed = file_step()(capsys, world)
    assert filed["ok"] is True, filed
    assert [
        (one["finding"], one["disposition"], one.get("worth"))
        for one in filed["result"]
    ] == [
        ("r1.1", "item", "later"),
        ("r1.2", "item", "no"),
        ("r1.3", "seen", None),
    ]
    assert (
        commits_of(world)[0] == f"docs(backlog): what review round 1 saw outside {SLUG}"
    )
    under = (world.worktree / "docs/backlog/the-notes-have-no-date.md").read_text()
    assert under.startswith("---\nworth: no\nwhere: NOTES.md\n")
    assert under.rstrip().endswith(
        "Decided against: nobody reads the notes by their day"
    )
    landing = world.record()["landing"]
    assert landing["checked"]["items_after"] == [
        HELD,
        "docs/backlog/the-notes-have-no-date.md",
    ]
    assert next_step(capsys, world)["result"]["step"] == "explainer"
    assert file_step()(capsys, world)["refusal"]["code"] == "not-due"
    landed_from_propose(capsys, world)
    assert run_git(world.repo.origin, "show", f"main:{HELD}").startswith(
        "---\nworth: later"
    )
    assert world.acts.counted()["commit"] == 1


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


def read_refused(capsys: pytest.CaptureFixture[str], world: World) -> Envelope:
    """`lem land read SLUG`, which Jev's read of an item refuses before the brief."""
    envelope = lem(capsys, world.checkout, "land", "read", SLUG)
    assert envelope["ok"] is False, envelope
    return envelope["refusal"]


def test_the_read_asks_jev_about_a_builder_s_item_before_the_review_reads_the_tip(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto(capsys, world, "checks")
    judge = judge_of(world)
    judge.over[OVER["title"]] = 0.81
    # The polish pass files an item with `worth: no` in a commit of its own.
    item = HELD_TEXT.replace("worth: later", "worth: no") + (
        "\nDecided against: one reader of the README asked for it.\n"
    )
    changed(capsys, world, {HELD: item}, "docs(backlog): the README names no licence")
    refused = read_refused(capsys, world)
    assert refused["code"] == "jev-over"
    assert f'"{HELD}" (Jev: 0.81)' in refused["why"]
    assert "a commit" in refused["fix"]
    assert world.record()["landing"].get("reviews", []) == []
    # A builder makes the item `worth: later` in a commit; the checks run on the new tip.
    changed(
        capsys, world, {HELD: HELD_TEXT}, "docs(backlog): the licence is worth later"
    )
    assert next_step(capsys, world)["result"]["step"] == "read"
    reviewed(capsys, world, outside=[])
    tip = run_git(world.worktree, "rev-parse", "HEAD")
    assert world.record()["landing"]["reviews"][-1]["tip"] == tip
    proposed = proposal(capsys, world)
    assert proposed["ok"] is True, proposed
    assert proposed["result"]["green"] is True
    assert world.forge.bodies[1].startswith("**Green.**")
    assert [defect.title for defect in judge.asked] == [OVER["title"]]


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


STALE = {
    "where": "NOTES.md:stale",
    "title": "the notes keep a stale link",
    "what": "NOTES.md links to a page the wiki moved",
    "bar": "under",
    "why": "nobody follows the link",
}


def test_file_asks_jev_before_its_one_commit_and_the_review_still_covers_the_tip(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    world = made(tmp_path, monkeypatch)
    upto_review(capsys, world)
    judge = judge_of(world)
    judge.over[UNDER["title"]] = 0.77
    judge.over[STALE["title"]] = 0.30
    reviewed(capsys, world, outside=[UNDER, STALE])
    filed = file_step()(capsys, world)
    assert filed["ok"] is True, filed
    # Criterion 2: `file` itself keeps Jev's 0.30 read of the item that stays `worth: no`.
    reads = world.record()["landing"].get("jev", [])
    assert [(read.get("path"), read.get("score")) for read in reads] == [
        (None, 0.77),
        (None, 0.30),
    ]
    assert [(one["finding"], one.get("worth")) for one in filed["result"]] == [
        ("r1.1", "later"),
        ("r1.2", "no"),
    ]
    assert commits_of(world) == [
        f"docs(backlog): what review round 1 saw outside {SLUG}"
    ]
    raised = (world.worktree / "docs/backlog/the-notes-have-no-date.md").read_text()
    assert raised.startswith("---\nworth: later\nwhere: NOTES.md\n")
    assert "Decided against" not in raised
    kept = (world.worktree / "docs/backlog/the-notes-keep-a-stale-link.md").read_text()
    assert kept.rstrip().endswith("Decided against: nobody follows the link")
    # The checks and the review cover the tip by the items `file` added.
    assert next_step(capsys, world)["result"]["step"] == "explainer"
    assert explained(capsys, world)["ok"] is True
    proposed = proposal(capsys, world)
    assert proposed["ok"] is True, proposed
    assert proposed["result"]["green"] is True
    assert world.forge.bodies[1].startswith("**Green.**")
    stale = next(
        line
        for line in world.details().splitlines()
        if line.startswith("- `docs/backlog/the-notes-keep-a-stale-link.md`")
    )
    assert stale.endswith("Jev: 0.30")
    assert [defect.title for defect in judge.asked] == [UNDER["title"], STALE["title"]]
