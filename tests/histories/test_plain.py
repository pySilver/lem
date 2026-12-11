"""The plain fast-track landing, from `ready` to `landed` and `ended`, against the model: the due
step at each point, the record after each step, the forge's calls and the owner's lines
(`landing.md` B and C; the design's part 8, `histories`)."""

from msgspec.structs import replace

from histories.story import Story
from lem.model.landing import propose
from lem.model.landing.world import Held
from unit.landing.worlds import OTHER, SEEN


def test_propose_holds_only_while_the_forge_has_the_tip_as_lem_pushed_it() -> None:
    story = Story()
    for act in (story.start, story.base, story.checks, story.read, story.file):
        act()
    made = story.proposal()
    assert isinstance(made, propose.Proposal)
    story.write(proposed=made.proposed)
    assert story.due().step == "propose"
    assert story.due().why == "no pull request proposes this tip"
    story.write(phase="open")
    story.moved("open")
    assert (
        propose.holds(story.record, story.world).why
        == "the tip is not on the forge as Lem pushed it"
    )
    story.push(made)
    assert (
        propose.holds(story.record, story.world).why
        == "the tip is not on the forge as Lem pushed it"
    )
    story.request(made)
    story.effect(pull=replace(SEEN, head=OTHER))
    assert (
        propose.holds(story.record, story.world).why
        == "the pull request's head is not this tip"
    )
    story.request(made)
    assert propose.holds(story.record, story.world) == Held(
        why="pull request 1 proposes this tip"
    )
