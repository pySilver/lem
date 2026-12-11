"""The merge agent's answers and the merge call, told against the model (`landing.md` E, "Two
unusable answers", "No answer", "Stop or lost reply around the merge call", "Forge took the call,
not merged yet", "GitHub refuses", "Stale tap"): two answers that cannot be recorded settle the
read, with no third; an intent on record is replaced by the merge, the queue or GitHub's
refusal, and stays, with the owner asked, while only an open request is visible."""

from msgspec.structs import replace

from histories.story import TITLE, Story, opened
from lem.kernel import clock
from lem.model.landing import merge, reconcile_queue
from lem.model.landing.merge_asked import Asked
from lem.model.landing.queue_evidence import Event
from unit.landing.merges import WORD
from unit.landing.worlds import OTHER, SEEN, TIP

BY_MERGER = Asked(by="merger", via="server", subject=TITLE)


def merge_calls(story: Story) -> list[str]:
    """The merge calls that went to the forge."""
    return [call for call in story.calls if call.startswith("merge ")]


def test_a_merge_the_forge_took_and_holds_in_its_queue_is_followed_to_its_merge() -> (
    None
):
    story = opened()
    story.merge(BY_MERGER)
    entry = Event(id="entry", at=story.world.now, head=TIP)
    story.effect(pull=replace(SEEN, queued="the merge queue", queue_event=entry))
    story.reconcile()
    accepted = story.landing.accepted
    assert accepted is not None
    assert (accepted.tip, accepted.queued) == (TIP, "the merge queue")
    assert story.due().step == "merged"
    waits = reconcile_queue.queued(story.record, story.world)
    assert story.refused(waits).code == "queued"
    story.forge_merged()
    assert story.due().step == "merged"
    assert merge_calls(story) == [f"merge squash {TIP}"]


def test_a_merge_github_refused_is_kept_for_its_tip_and_only_the_owner_s_word_merges() -> (
    None
):
    story = opened()
    story.merge(BY_MERGER)
    entry = Event(id="entry", at=story.world.now, head=TIP)
    removed = replace(entry, id="removal")
    story.effect(
        pull=replace(
            SEEN,
            dequeued="a required check failed",
            queue_entered=entry,
            queue_event=removed,
        )
    )
    story.reconcile()
    refused = story.landing.refused
    assert refused is not None
    assert (refused.source, refused.line, refused.tip) == (
        "github",
        "a required check failed",
        TIP,
    )
    found = story.due()
    assert (found.step, found.by) == ("merge", "owner")
    assert found.why.startswith("GitHub refused the merge of this tip")
    again = story.refused(merge.decide(story.record, story.world, BY_MERGER, "e" * 40))
    assert again.code == "github"
    owner = Asked(by="owner", via="board", tip=TIP, subject=TITLE, proof=WORD)
    story.merge(owner)
    assert merge_calls(story) == [f"merge squash {TIP}", f"merge squash {TIP}"]


def test_a_stop_with_only_an_open_request_visible_keeps_the_intent_and_asks_the_owner() -> (
    None
):
    story = opened()
    story.merge(BY_MERGER)
    intent = story.landing.intent
    assert intent is not None
    story.reconcile()
    assert story.landing.intent == intent
    assert story.said[-1] == (
        f"a merge call for {TIP} went out at {clock.compact(intent.at)}, and GitHub shows "
        f"{SEEN.url} open: the call may not have reached it, and no new call goes unasked"
    )
    found = story.due()
    assert (found.step, found.why) == (
        "merge",
        "a merge call is on record: it is reconciled first",
    )
    assert merge_calls(story) == [f"merge squash {TIP}"]


def test_a_stale_tap_of_the_owner_merges_nothing() -> None:
    story = opened()
    tap = Asked(by="owner", via="board", tip=OTHER, subject=TITLE, proof=WORD)
    refused = story.refused(merge.decide(story.record, story.world, tap, "e" * 40))
    assert refused.code == "tip"
    assert refused.why == (
        f"the owner's merge names {OTHER}, and the proposal is {TIP}: nothing was merged"
    )
    assert merge_calls(story) == []
