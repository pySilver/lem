"""The merge rule with who merges as the team's, the local and the developer's home file join
(`settings/land.py`): where only his own files say `branch.land = "owner"`, the merge is his at
each reader (`merge.authority`, the proposal, the merge under its lock, the owner's list, the
server's merge), and the words say that it is his own settings, not the project's."""

from typing import TYPE_CHECKING
from unittest.mock import Mock, patch

import pytest
from msgspec.structs import replace

from lem.app.landing import merge as merge_app
from lem.app.landing import merge_called, merge_world, pr_head, pr_text
from lem.app.owner import forge
from lem.board.duties import merge as merge_duty
from lem.kernel.errors import Refusal
from lem.model.landing import merge, merge_call, propose, propose_notes
from lem.model.landing.merge_careful import Known
from lem.model.landing.world import Rules
from lem.model.owner import merging, waiting
from lem.model.owner.looks import Look, MergeBasis
from unit.landing.merges import BY_MERGER, BY_OWNER, code_of, facing, opened
from unit.landing.proposals import full, with_landing
from unit.landing.test_propose import FACTS, SMALL_NOTES, decided
from unit.landing.worlds import PREPARED, REVIEWED, TREE, task, world
from unit.owner import looked

if TYPE_CHECKING:
    from pathlib import Path

AGENT = Rules(base="main", commands=("true",))
PROJECT = Rules(base="main", land="owner", commands=("true",))
OWN = Rules(base="main", land="owner", own_land=True, commands=("true",))


def test_his_own_files_make_the_merge_his_and_the_words_say_whose_they_are() -> None:
    record = opened()
    assert merge.authority(record, facing(rules=AGENT)) is None
    assert merge.authority(record, facing(rules=PROJECT)) == merge.LAND_OWNER
    assert merge.authority(record, facing(rules=OWN)) == merge.LAND_OWN
    assert merge.LAND_OWN == (
        'the owner\'s own settings make each merge his: branch.land is "owner" in his '
        "home or local file, not in .lem/settings.toml"
    )
    due = merge.due(record, facing(rules=OWN))
    assert (due.by, due.why) == ("owner", f"the owner merges it: {merge.LAND_OWN}")


def test_the_merge_under_its_lock_refuses_the_merge_agent_and_takes_the_owners_word() -> (
    None
):
    record = opened()
    assert isinstance(
        merge.decide(record, facing(rules=AGENT), BY_MERGER, TREE), merge_call.Merging
    )
    refused = merge.decide(record, facing(rules=OWN), BY_MERGER, TREE)
    assert code_of(refused) == "merger-rule"
    assert isinstance(refused, Refusal)
    assert refused.why == f"the merge agent may not merge: {merge.LAND_OWN}"
    assert isinstance(
        merge.decide(record, facing(rules=OWN), BY_OWNER, TREE), merge_call.Merging
    )


def test_the_owners_list_with_no_world_reads_whose_word_it_is() -> None:
    record = opened()
    own = Known(land="owner", own_land=True)
    assert merge.authority(record, verdict=False, known=own) == merge.LAND_OWN
    project = Known(land="owner")
    assert merge.authority(record, verdict=False, known=project) == merge.LAND_OWNER
    agent = Known(land="agent", own_land=False)
    assert merge.authority(record, verdict=False, known=agent) is None


def test_the_board_calls_him_the_server_merges_nothing_and_the_row_says_why() -> None:
    found = looked.opened(proposed=looked.proposed(), reads=(looked.read("merge"),))
    record = found.record
    agent = MergeBasis(tree=looked.TREE, base=looked.BASE, land="agent")
    assert merging.merge_wait(Look(record=record, basis=agent)) == merging.MERGES
    own = replace(agent, land="owner", own_land=True)
    seen = Look(record=record, basis=own)
    assert merging.merge_wait(seen) == merging.OWNER
    assert merging.owner_reason(seen) == merge.LAND_OWN
    assert merge_duty.merger_of(record, forge.Look(), frozenset(), own) is None
    rows = waiting.rows((seen,), now=looked.LATER)
    assert ("review", merge.LAND_OWN) in [(row.kind, row.why) for row in rows]


def proposal_of(rules: Rules, careful: tuple[str, ...] = ()) -> str:
    """The pull request's text of a green proposal under `rules`."""
    record = with_landing(full(), reviews=(replace(REVIEWED, kind="full"),))
    made = propose.made(record, world(rules=rules), careful)
    notes = propose_notes.parsed(FACTS.notes)
    assert not isinstance(notes, Refusal)
    proposal = propose.Proposal(
        push=False,
        proposed=made,
        careful=careful,
        notes=notes,
        own_land=rules.own_land,
    )
    return pr_text.body(record, proposal, FACTS)


def test_the_proposal_names_him_and_its_text_says_it_is_his_own_settings() -> None:
    record = with_landing(full(), reviews=(replace(REVIEWED, kind="full"),))
    assert propose.made(record, world(rules=OWN), ()).who_acts == "owner"
    assert pr_head.OWN_MERGES in proposal_of(OWN).splitlines()
    assert pr_head.OWN_MERGES not in proposal_of(PROJECT).splitlines()
    assert pr_head.OWN_MERGES not in proposal_of(AGENT).splitlines()
    assert pr_head.OWN_MERGES == (
        'The owner merges it, by his own settings: branch.land is "owner" in his home or '
        "local file, not in .lem/settings.toml."
    )


def test_a_careful_change_he_merges_by_his_own_settings_names_them_not_careful() -> (
    None
):
    out = proposal_of(OWN, ("it charges money",)).splitlines()
    shown = [line for line in out if line.startswith("**Careful**")]
    assert len(shown) == 1
    assert "so the owner merges it" not in shown[0]
    assert out[out.index(shown[0]) + 1] == pr_head.OWN_MERGES


def test_the_proposal_carries_whose_word_it_is_from_the_world() -> None:
    record = task(**PREPARED)
    own = decided(record, SMALL_NOTES, rules=OWN)
    assert not isinstance(own, Refusal)
    assert (own.own_land, own.proposed.who_acts) == (True, "owner")
    project = decided(record, SMALL_NOTES, rules=PROJECT)
    assert not isinstance(project, Refusal)
    assert (project.own_land, project.proposed.who_acts) == (False, "owner")


def test_a_home_line_written_after_the_world_was_gathered_counts_for_the_merge_under_its_lock(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The order of the merge under its lock: the world is gathered with `land = "agent"`,
    then the decision reads git for the tree of the checks' base, and during that read the
    owner writes `land = "owner"` in his home file; the settings are read last, so the merge
    agent is refused, and no call goes."""
    checkout = tmp_path / "checkout"
    (checkout / ".git").mkdir(parents=True)
    (checkout / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
    (checkout / ".lem").mkdir()
    (checkout / ".lem" / "settings.toml").write_text(
        "[branch]\nbase = 'main'\nland = 'agent'\n"
    )
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    record = opened()
    gathered = facing(rules=AGENT)
    assert isinstance(
        merge.decide(record, gathered, BY_MERGER, TREE), merge_call.Merging
    )
    context = Mock(record=record, world=gathered)
    context.workspace.checkout = checkout
    context.write.return_value = record

    def tree_while_he_writes(_: object) -> str:
        """The read of git for the checks' base, during which the owner saves his line."""
        (tmp_path / "config" / "lem").mkdir(parents=True)
        (tmp_path / "config" / "lem" / "settings.toml").write_text(
            "[branch]\nland = 'owner'\n"
        )
        return TREE

    with (
        patch.object(merge_world, "checks_tree", side_effect=tree_while_he_writes),
        patch.object(merge_called, "called") as called,
        pytest.raises(Refusal) as stopped,
    ):
        merge_app.locked(context, BY_MERGER)
    assert stopped.value.code == "merger-rule"
    assert stopped.value.why == f"the merge agent may not merge: {merge.LAND_OWN}"
    called.assert_not_called()
    context.ports.forge.merge.assert_not_called()
