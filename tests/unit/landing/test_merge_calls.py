"""One merge call (`app/landing/merge.py`, `act` and `locked`; `merge_called.called`;
`merge_word`): the intent is on record before the forge's call, a call that ends with no answer
keeps it, and a second merge is refused with `intent` and calls nothing; only the owner's word
that names that call's moment and commit calls again, and `--checked` with no call on record is
refused (C037, C038). A tip GitHub refused is not tried again by the server's standing merge
(C039).

The calls of `act` run over a workspace in the case's folder, `ModelGit` and `LocalForge`
(`wiring.bound` replaced, `test_merge_authority.shop_of`), whose merge gives no answer."""

from typing import TYPE_CHECKING

import pytest
from msgspec.structs import replace

from fakes.owner_turns import heard
from fakes.ports import fake_ports
from fakes.records import MOMENT
from lem.app.landing import frame
from lem.app.landing import merge as merge_app
from lem.app.landing.world import gather
from lem.kernel import clock
from lem.kernel.errors import Refusal
from lem.model.landing import merge, merge_call
from lem.model.landing.merge_asked import Asked
from lem.ports.faults import Unanswered
from lem.records.landing.record import Landing
from lem.store import tasks
from unit.landing.export_notes import SLUG
from unit.landing.merges import SUBJECT, facing, opened
from unit.landing.test_merge_approval import GITHUB, approved, landed
from unit.landing.test_merge_authority import TEAM, Shop, shop_of
from unit.landing.worlds import BRANCH, TIP, TREE

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from lem.ports.forge_facts import MergeMethod, MergeText
    from lem.records.landing.merge import MergeIntent

MERGER = Asked(by="merger", via="session", subject=SUBJECT)
# A commit no merge call named.
OTHER = "2" * 40


class Lost:
    """The forge's merge whose answer never comes back: it counts the waiting tasks
    (`at_call`), notes the intent the record holds at that moment, and raises `Unanswered`."""

    def __init__(self, shop: Shop) -> None:
        self.shop = shop
        self.calls: list[tuple[int, str]] = []
        self.seen: list[MergeIntent | None] = []

    def __call__(
        self,
        number: int,
        head: str,
        method: MergeMethod,
        text: MergeText,
        *,
        at_call: Callable[[], None],
    ) -> None:
        at_call()
        self.seen.append((self.shop.record.landing or Landing()).intent)
        self.calls.append((number, head))
        raise Unanswered("gh", "error connecting to api.github.com")


def acted(shop: Shop, asked: Asked) -> object:
    """`merge.act` for `asked` on the record and the world as they are now, with his typed word
    as the check of a merge in the owner's name (`fakes.owner_turns.heard`)."""
    ports = fake_ports(shop.git, shop.forge)
    record = shop.record
    world = gather(ports, shop.space, record, MOMENT, fetch=False)
    context = frame.Context(
        ports=ports, workspace=shop.space, record=record, world=world
    )
    return merge_app.act(
        context, asked=asked, say=lambda line: None, hear=heard
    )


def his_word(shop: Shop, checked: str) -> Asked:
    """The owner's word for the proposed tip, over the merge call of the moment `checked`."""
    tip = shop.git.remote[BRANCH]
    return Asked(by="owner", via="board", tip=tip, subject=SUBJECT, checked=checked)


def stamp(intent: MergeIntent | None) -> str:
    """The moment of the merge call, as the refusal that asks him to check GitHub names it."""
    assert intent is not None
    return clock.compact(intent.at)


def other_tip(shop: Shop) -> None:
    """The intent on record names another commit than the proposed tip."""
    record = shop.record
    landing = record.landing or Landing()
    intent = landing.intent
    assert intent is not None
    moved = replace(landing, intent=replace(intent, tip=OTHER))
    tasks.update(
        shop.space.state,
        SLUG,
        lambda _: replace(record, landing=moved),
        record.revision,
    )


# Each second merge: whether a merge call with no answer came first, an edit of the record
# after it, the merge asked for (from the shop and the intent on record), and the refusal's
# code, or None where the second call reaches the forge; and the forge's calls in all.
type Ask = Callable[[Shop, MergeIntent | None], Asked]
SECOND: dict[str, tuple[bool, Callable[[Shop], None] | None, Ask, str | None, int]] = {
    "the same merge again": (True, None, lambda shop, _: MERGER, "intent", 1),
    "his word for the call's moment and commit": (
        True,
        None,
        lambda shop, intent: his_word(shop, stamp(intent)),
        None,
        2,
    ),
    "his word for another moment": (
        True,
        None,
        lambda shop, _: his_word(shop, "20261125T100000Z"),
        "intent",
        1,
    ),
    "the merge agent with the call's moment": (
        True,
        None,
        lambda shop, intent: replace(
            MERGER, tip=shop.git.remote[BRANCH], checked=stamp(intent)
        ),
        "intent",
        1,
    ),
    "his word for another commit than the call's": (
        True,
        other_tip,
        lambda shop, intent: his_word(shop, stamp(intent)),
        "intent",
        1,
    ),
    "his word with --checked and no call on record": (
        False,
        None,
        lambda shop, _: his_word(shop, "20261125T100000Z"),
        "checked",
        0,
    ),
}


@pytest.mark.parametrize("second", SECOND)
def test_merge_intent_a_call_with_no_answer_is_called_again_only_on_his_word_for_it(
    second: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    first, edit, ask, code, calls = SECOND[second]
    shop = shop_of(tmp_path, monkeypatch, TEAM.format(land="agent"), None)
    lost = Lost(shop)
    monkeypatch.setattr(shop.forge, "merge", lost)
    intent = None
    if first:
        with pytest.raises(Unanswered):
            acted(shop, MERGER)
        intent = (shop.record.landing or Landing()).intent
        assert intent is not None
        assert lost.seen == [intent]
        if edit is not None:
            edit(shop)
    asked = ask(shop, intent)
    if code is None:
        with pytest.raises(Unanswered):
            acted(shop, asked)
    else:
        with pytest.raises(Refusal) as refused:
            acted(shop, asked)
        assert refused.value.code == code
    assert len(lost.calls) == calls


# The server's standing merge of an approved task, with GitHub's refusal of its tip on record
# or none; with none, the same ask merges.
STANDING = Asked(by="owner", via="server", tip=TIP, standing=True, subject=SUBJECT)
APPROVED = approved(opened(), facing())
REFUSED_TIPS = {
    "none on record": (APPROVED, True),
    "GitHub refused the tip": (landed(APPROVED, refused=GITHUB), False),
}


@pytest.mark.parametrize("refused", REFUSED_TIPS)
def test_merge_calls_the_servers_standing_merge_does_not_try_a_tip_github_refused(
    refused: str,
) -> None:
    record, merges = REFUSED_TIPS[refused]
    found = merge.decide(record, facing(), STANDING, TREE)
    assert isinstance(found, merge_call.Merging) is merges, found
