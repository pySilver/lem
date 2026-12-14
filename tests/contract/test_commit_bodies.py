"""The bodies of a range's commits, which only git shows: the `Git` port gives the body of each
commit of a range, oldest first (`GitChanges.bodies`), in the CLI adapter and in the model of
`tests/fakes/git.py`, so that the review's inputs and the pull request read each repair's list of
places from the message of the commit that fixed them
(`docs/plans/2026-12-14-each-place-of-a-rule-listed.md`, criterion 2, rule C and task 3).

Each case runs the same story on real git in a throwaway repository and on `ModelGit`
(`ranges.py`).
"""

from typing import TYPE_CHECKING

import pytest

from contract import ranges
from lem.model.landing import repair_list

if TYPE_CHECKING:
    from pathlib import Path

RULE = "the first start mark of a session counts as its first start"
SEARCH = 'rg -n "first_start|queued" src'
CODEX = "src/codex_read.py:first_start"
CLAUDE = "src/claude_read.py:first_start"
# The message of a repair commit: its subject, a line of prose, and the block of rule C.
REPAIR = "\n".join(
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
    )
)


@pytest.fixture(params=ranges.KINDS)
def repository(request: pytest.FixtureRequest, tmp_path: Path) -> ranges.Repository:
    """The story's repository, on real git and on git's model."""
    return ranges.made(request.param, tmp_path)


def test_the_bodies_of_a_range_come_oldest_first_with_each_block_as_written(
    repository: ranges.Repository,
) -> None:
    base = ranges.tip_of(repository)
    feature = repository.commit({"login.py": b"enabled = False\n"}, "feat: the login")
    repair = repository.commit({"src/codex_read.py": b"first = 1\n"}, REPAIR)
    plain = repository.commit(
        {"README.md": b"The login, again.\n"}, "docs: the login\n\nA plain body."
    )
    found = repository.port.bodies(repository.where, base, plain)
    assert [one.sha for one in found] == [feature, repair, plain]
    # the repair's block reads in the form from its body, as its builder wrote it
    [block] = repair_list.blocks(found[1].body)
    assert (block.rule, block.search, block.in_form) == (RULE, SEARCH, True)
    assert [(one.where, one.state) for one in block.places] == [
        (CODEX, "fixed"),
        (CLAUDE, "fixed"),
    ]
    # a commit with no block gives none
    assert repair_list.blocks(found[0].body) == ()
    assert repair_list.blocks(found[2].body) == ()
    # the range starts after its first commit
    assert [
        one.sha for one in repository.port.bodies(repository.where, repair, plain)
    ] == [plain]
