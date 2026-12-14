"""Each repair's list of places reaches the next review round and the pull request
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, criteria 2, 3 and 5, rule C and task 3).

The repair of a must-fix writes one block for each rule in the message of each commit that fixes
a place of it: `repair of:`, `rule:`, `search:`, then one line `- PATH:SYMBOL: fixed | keeps it`
for each place. A pure function reads the blocks of one message (`model/landing/repair_list.py`,
`blocks`); a block that does not read in the form keeps its text and says so, and is never left
out. The review's inputs (`review_brief.Inputs.repairs`) hold each block of the commits of the
review's range, with its commit, oldest first, and the early read gets the same by
`review_brief.inputs`. The proposal's facts (`Facts.repairs`) hold the same blocks, and the pull
request's body has a closed fold "Repairs" with one line for each block (its rule, its search and
its places), one of the body's parts under GitHub's limit, and its details the same line under a
heading of their own. A branch with no block gives no list, no fold and no heading (criterion 5).

The inputs and the facts are read through `lem land read`, `lem land early` and
`propose_seen.gathered` over git's model (`tests/fakes/git.py`); the bodies of a range on real git
are a contract case (`tests/contract/test_commit_bodies.py`).
"""

from typing import TYPE_CHECKING

from msgspec.structs import replace

from lem.app.landing import frame, pr_folds, pr_text, propose_seen
from lem.app.landing.world import gather
from lem.model.landing import repair_list
from lem.model.landing.propose_facts import Facts
from unit.landing.briefs import early_read, read_brief
from unit.landing.proposals import FULL_NOTES, full
from unit.landing.test_early_work_of_its_run import shop
from unit.landing.test_short_body import body_of, details_of, fold_of, proposal_of
from unit.landing.worlds import MOMENT

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from unit.landing.test_early_work_of_its_run import Shop

RULE = "the first start mark of a session counts as its first start"
SEARCH = 'rg -n "first_start|queued|goal" src/lem/sessions'
CODEX = "src/lem/sessions/codex_read.py:first_start"
CLAUDE = "src/lem/sessions/claude_read.py:first_start"
OTHER_RULE = "a queued prompt is no first start"
OTHER_SEARCH = "rg -n queued src/lem/sessions"
QUEUED = "src/lem/sessions/queue.py:queued"
# The repair of m1.1: its subject, a line of prose, and one block of two places.
ONE_RULE = "\n".join(
    (
        "fix(review): the first start mark counts in each reader",
        "",
        "Round 1 found the Codex reader; the Claude reader breaks the same rule.",
        "",
        "repair of: review 1",
        f"rule: {RULE}",
        f"search: {SEARCH}",
        f"- {CODEX}: fixed",
        f"- {CLAUDE}: fixed",
        "",
        "Co-Authored-By: A Builder <builder@example.com>",
    )
)
# A repair of two must-fixes of two rules, the second by the owner's repair at the merge, whose
# place keeps its rule.
TWO_RULES = "\n".join(
    (
        "fix(review): m1.2 and the owner's repair",
        "",
        "repair of: review 2",
        f"rule: {RULE}",
        f"search: {SEARCH}",
        f"- {CODEX}: fixed",
        "",
        "repair of: the owner's repair at the merge",
        f"rule: {OTHER_RULE}",
        f"search: {OTHER_SEARCH}",
        f"- {QUEUED}: keeps it",
    )
)
# A block with no `search:` line, then one in the form: the first keeps its text and says that it
# does not read in the form, and the second still reads.
UNREAD = (
    "repair of: review 3",
    f"rule: {RULE}",
    f"- {CODEX}: fixed",
)
BROKEN = "\n".join(
    (
        "fix(review): m3.1",
        "",
        *UNREAD,
        "",
        "repair of: review 3",
        f"rule: {OTHER_RULE}",
        f"search: {OTHER_SEARCH}",
        f"- {QUEUED}: fixed",
    )
)
REPAIRS = pr_folds.opening("Repairs")
SHA = "a" * 40


def places(block: repair_list.Repair) -> list[tuple[str, str]]:
    """Each place of a block, with what its repair did there."""
    return [(one.where, one.state) for one in block.places]


# ---- criterion 2: the blocks of one message ----


def test_a_message_gives_each_block_of_rule_c_in_its_order() -> None:
    [one] = repair_list.blocks(ONE_RULE)
    assert (one.of, one.rule, one.search, one.in_form) == (
        "review 1",
        RULE,
        SEARCH,
        True,
    )
    assert places(one) == [(CODEX, "fixed"), (CLAUDE, "fixed")]
    # two must-fixes of two rules: two blocks, in the message's order
    first, second = repair_list.blocks(TWO_RULES)
    assert (first.of, first.rule, places(first)) == (
        "review 2",
        RULE,
        [(CODEX, "fixed")],
    )
    assert (second.of, second.rule, second.search) == (
        "the owner's repair at the merge",
        OTHER_RULE,
        OTHER_SEARCH,
    )
    assert places(second) == [(QUEUED, "keeps it")]


def test_a_block_out_of_the_form_keeps_its_text_and_is_never_left_out() -> None:
    unread, read = repair_list.blocks(BROKEN)
    assert unread.in_form is False
    assert unread.text.splitlines() == list(UNREAD)
    assert (read.rule, read.in_form, places(read)) == (
        OTHER_RULE,
        True,
        [(QUEUED, "fixed")],
    )


def test_a_message_with_no_block_gives_none() -> None:
    prose = "fix: the login\n\nThe rule: one session, one first start.\n"
    assert repair_list.blocks(prose) == ()
    assert repair_list.blocks("fix: the login") == ()


# ---- criterion 2: the pull request's line of each block ----


def repaired_facts(*messages: str) -> Facts:
    """The proposal's facts of a branch whose repair commits carry `messages`."""
    found = tuple(
        replace(one, commit=SHA)
        for text in messages
        for one in repair_list.blocks(text)
    )
    return Facts(notes=FULL_NOTES, repairs=found)


def naming(lines: list[str], *words: str) -> list[str]:
    """The lines that name each of `words`."""
    return [line for line in lines if all(word in line for word in words)]


def test_the_pull_request_has_one_line_for_each_repair_in_its_fold_and_its_details() -> (
    None
):
    record, facts = full(), repaired_facts(ONE_RULE)
    lines = body_of(record, facts).splitlines()
    folded = fold_of(lines, REPAIRS)
    assert len(naming(folded, RULE, SEARCH, CODEX, CLAUDE)) == 1
    details = details_of(record, facts).splitlines()
    assert len(naming(details, RULE, SEARCH, CODEX, CLAUDE)) == 1
    assert "Repairs" in dict(pr_text.parts(record, proposal_of(record, facts), facts))
    # one line for each block: a job of two rules gives two lines
    both = repaired_facts(ONE_RULE, TWO_RULES)
    folded = fold_of(body_of(record, both).splitlines(), REPAIRS)
    assert len(naming(folded, RULE, SEARCH)) == 2
    assert len(naming(folded, OTHER_RULE, OTHER_SEARCH, QUEUED)) == 1


# ---- criteria 2 and 3: the review's inputs and the proposal's facts read the branch ----


def committed(place: Shop, message: str, body: bytes) -> str:
    """A commit of the builder's on the task's branch with `message`."""
    (place.worktree / "login.py").write_bytes(body)
    made = place.git.commit(place.worktree, message, ("login.py",))
    assert isinstance(made, str), made
    return made


def context_of(place: Shop) -> frame.Context:
    """The context of a landing step of the task, over git's model."""
    record = place.record()
    ports = frame.bound(place.space)
    world = gather(ports, place.space, record, MOMENT, fetch=False)
    return frame.Context(ports=ports, workspace=place.space, record=record, world=world)


def test_the_next_round_and_the_early_read_get_each_block_of_the_branch_oldest_first(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    first = committed(place, ONE_RULE, b"enabled = 1\n")
    second = committed(place, TWO_RULES, b"enabled = 2\n")
    place.based()
    wanted = (
        *(replace(one, commit=first) for one in repair_list.blocks(ONE_RULE)),
        *(replace(one, commit=second) for one in repair_list.blocks(TWO_RULES)),
    )
    assert len(wanted) == 3
    assert early_read(place).inputs.repairs == wanted
    assert read_brief(place).inputs.repairs == wanted
    # the proposal reads the same blocks for the pull request
    notes = tmp_path / "notes.md"
    notes.write_text(FULL_NOTES, encoding="utf-8")
    facts = propose_seen.gathered(context_of(place), str(notes))
    assert facts.repairs == wanted


# ---- criterion 5: no block, no list ----


def test_a_branch_with_no_block_gives_no_list_no_fold_and_no_heading(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    place = shop(tmp_path, monkeypatch, capsys)
    assert early_read(place).inputs.repairs == ()
    assert read_brief(place).inputs.repairs == ()
    notes = tmp_path / "notes.md"
    notes.write_text(FULL_NOTES, encoding="utf-8")
    facts = propose_seen.gathered(context_of(place), str(notes))
    assert facts.repairs == ()
    record = full()
    body = body_of(record, facts).splitlines()
    details = details_of(record, facts).splitlines()
    assert REPAIRS not in body
    assert naming(body, "Repairs") == []
    assert naming(details, "Repairs") == []
    assert "Repairs" not in dict(
        pr_text.parts(record, proposal_of(record, facts), facts)
    )
