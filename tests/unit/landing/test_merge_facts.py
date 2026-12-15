"""What the merge agent's brief gives in place of a `lem` command (`app/landing/merge_facts.py`,
`facts_of`): each review's own file, each decision with its story as `lem decisions list`
prints it, the path of each explainer page the pull request's text names, what must never go
wrong, and the bar file by its path, so that an agent whose shell runs in a sandbox, where
`lem decisions list` fails, runs no `lem` command for its read (criterion 2 of
`docs/plans/2026-12-14-merge-agent-reads-the-task-folder.md`).

The case runs on a workspace in the case's folder, `ModelGit` and `LocalForge`, with the record
of export-notes written over the shas the fake git made (`test_merge_authority.shop_of`), and
reads the facts as the brief writes them, as JSON."""

from typing import TYPE_CHECKING, Any

import msgspec
from msgspec.structs import replace

from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.app.landing import frame, merge_facts, review_files
from lem.app.landing.world import gather
from lem.kernel import paths
from lem.model.landing.explainer import FOLDER, PAGE
from lem.store import places, tasks
from unit.landing.export_notes import SLUG
from unit.landing.proposals import picked
from unit.landing.test_merge_authority import TEAM, Shop, shop_of
from unit.landing.worlds import REVIEWED

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from lem.records.record import Record

TOPIC = "The landing lets through a change that should not land."
SETTINGS = TEAM.format(land="agent") + f'\n[flow]\ntopics = ["{TOPIC}"]\n'
# The accepted answer of round 1, and its review file with one must-fix.
ANSWER = b'{"findings": [{"id": "r1.1", "severity": "must-fix"}]}\n'
MUST_FIX = "- r1.1 must-fix: `notes.md` drops the last note of the export.\n"
OWN_BAR = ".claude/agents/lem-builder.md"
# The owner's picks of his interview, whose line names the approved mockup (criterion 8 of
# `docs/plans/2026-12-14-clickable-mockup-before-the-yes.md`).
DIRECTIONS = "directions.md"
APPROVED = '- The approved mockup: `mockup-2.html` (his "it is right")\n'


def laid_out(shop: Shop) -> Record:
    """Export-notes with round 1's review file beside its accepted answer, two decisions with
    their stories, the criteria's page and the merge page of its tip, and the directions whose
    line names the approved mockup, in its folder."""
    record = shop.record
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    tip = landing.proposed.tip
    folder = places.task_folder(shop.space.state, SLUG)
    (folder / DIRECTIONS).write_text(APPROVED, encoding="utf-8")
    (folder / "reviews").mkdir(parents=True, exist_ok=True)
    (folder / "reviews" / "review-1.json").write_bytes(ANSWER)
    (folder / "reviews" / "review-1.md").write_text(MUST_FIX, encoding="utf-8")
    (folder / FOLDER / tip).mkdir(parents=True)
    (folder / FOLDER / "criteria-1.html").write_text("<p>Criteria</p>\n")
    (folder / FOLDER / tip / PAGE).write_text("<p>Merge</p>\n")
    reviewed = replace(REVIEWED, tip=tip, review=review_files.accepted_name(ANSWER))
    decided = (
        picked(1, "Which file", "the short one"),
        picked(2, "Which name", "the long one"),
    )
    made = replace(
        record,
        task=replace(record.task, decisions=decided),
        landing=replace(landing, reviews=(reviewed,)),
    )
    return tasks.update(shop.space.state, SLUG, lambda _: made, record.revision)


def brief_facts(shop: Shop) -> dict[str, Any]:
    """The facts of the brief of the proposed tip, as `merge_brief` writes them: JSON."""
    ports = fake_ports(shop.git, shop.forge)
    record = shop.record
    world = gather(ports, shop.space, record, MOMENT, fetch=False)
    context = frame.Context(
        ports=ports, workspace=shop.space, record=record, world=world
    )
    landing = record.landing
    assert landing is not None and landing.pull and landing.proposed
    found = merge_facts.facts_of(context, landing, (landing.pull, landing.proposed))
    return msgspec.json.decode(msgspec.json.encode(found))


def test_the_merge_brief_gives_the_review_files_decisions_pages_topics_and_bar(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    shop = shop_of(tmp_path, monkeypatch, SETTINGS, None)
    record = laid_out(shop)
    landing = record.landing
    assert landing is not None and landing.proposed is not None
    tip = landing.proposed.tip
    folder = places.task_folder(shop.space.state, SLUG)
    facts = brief_facts(shop)

    listed = facts.get("decisions_listed") or []
    assert [
        (one["state"], one["decision"]["id"], one["decision"]["story"]["case"])
        for one in listed
    ] == [
        ("taken", 1, ["1. One step.", "2. Another."]),
        ("taken", 2, ["1. One step.", "2. Another."]),
    ]
    # The key a brief of the release before gave alone keeps its value.
    assert facts["decisions"] == f"lem decisions list {SLUG}"
    assert facts.get("explainers") == [
        str(folder / FOLDER / "criteria-1.html"),
        str(folder / FOLDER / tip / PAGE),
    ]
    assert facts.get("topics") == [TOPIC]
    # Criterion 1's quote reads each review's own file, which the brief names too.
    assert facts.get("review_texts") == [str(folder / "reviews" / "review-1.md")]
    # The merge agent reads the approved mockup by the line of the task's directions.
    assert facts["files"].get("directions") == str(folder / DIRECTIONS)
    lems = paths.lasting(paths.root()) / "agents" / "lem-builder.md"
    assert facts.get("bar_file") == str(lems)

    own = shop.space.checkout / OWN_BAR
    own.parent.mkdir(parents=True)
    own.write_text("6. A defect outside your task is listed.\n", encoding="utf-8")
    assert brief_facts(shop).get("bar_file") == str(own)
