"""The personas' count of the ladder (`ladder.by_personas`), criterion 4 of
`docs/plans/2026-12-11-small-landing-defects-from-the-suite-designs.md`: a vote is one persona in
one model family, so the same vote typed again, in any spacing or case, counts once, and one persona
in two families is two votes."""

from lem.model.decisions import ladder
from lem.model.decisions.log import VOTE

ONE_VOTE = ("Ania, opus=A", "Ania,opus=A", "ania , Opus=A")


def counted(*typed: str) -> str | None:
    """The code of the count's refusal for the votes as `--vote` takes them, or None when the
    personas settle the decision on `A`."""
    votes = ladder.said_pairs(typed, "--vote", VOTE)
    refusal = ladder.by_personas(votes, "A")
    return None if refusal is None else refusal.code


def test_one_persona_in_one_family_typed_three_ways_is_one_vote() -> None:
    assert counted(*ONE_VOTE) == "not-settled"


def test_one_persona_in_two_families_is_two_votes() -> None:
    assert counted("Ania, opus=A", "Ania, sol=A") is None
    assert counted(*ONE_VOTE, "Ania, sol=A") is None
