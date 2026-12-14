"""What GitHub's answer to a merge call becomes (`adapters/forge_gh_pulls.py`, `outcome` and
`denied`): a pull request the forge shows merged is the merge with its three commits, also when
gh exits non-zero; one taken with no merge commit yet is the queue's receipt; GitHub's own words
of a refusal give a head behind its base, a head that changed, a conflict and a rule of the base
branch; and words that are not GitHub's own (a lost connection) are no answer, never a refusal,
so the intent stays for the reconcile (C040)."""

import subprocess

import pytest
from msgspec.structs import replace

from lem.adapters.forge_gh_pulls import outcome
from lem.ports.faults import Unanswered
from lem.ports.forge_facts import (
    MergeBehind,
    MergeDenied,
    MergeDone,
    MergeTaken,
    Pull,
)
from unit.landing.worlds import BASE, BRANCH, MERGE, PULL, TIP

# The pull request as the forge shows it after the call: still open, and merged.
OPEN = Pull(
    number=1,
    url=PULL.url,
    title="Export the notes",
    state="open",
    head=TIP,
    head_ref=BRANCH,
    base="main",
)
MERGED = replace(
    OPEN, state="merged", merge_commit=MERGE, merged_head=TIP, base_parent=BASE
)
DONE = MergeDone(commit=MERGE, merged_head=TIP, base_parent=BASE)
BEHIND = (
    "X Pull request #1 is not mergeable: the head branch is not up to date with the "
    "base branch."
)
MODIFIED = "GraphQL: Head branch was modified. Review and try the merge again. (mergePullRequest)"
CONFLICT = "GraphQL: Pull Request has merge conflicts (mergePullRequest)"
RULE = 'GraphQL: Required status check "checks" is expected. (mergePullRequest)'

# Each answer: gh's exit, what it said on standard error, the pull request the forge shows
# after the call, and the result, or `Unanswered` for an answer that says nothing of the merge.
ANSWERS: dict[str, tuple[int, str, Pull, object]] = {
    "merged": (0, "", MERGED, DONE),
    "merged, and gh exits non-zero": (1, "error reading the reply", MERGED, DONE),
    "taken, no merge commit yet": (
        0,
        "",
        replace(OPEN, queued="the merge queue"),
        MergeTaken(queued="the merge queue"),
    ),
    "behind": (1, BEHIND, OPEN, MergeBehind(said=BEHIND)),
    "head changed": (1, MODIFIED, OPEN, MergeDenied(kind="tip", said=MODIFIED)),
    "conflict": (1, CONFLICT, OPEN, MergeDenied(kind="base", said=CONFLICT)),
    "branch rule": (1, RULE, OPEN, MergeDenied(kind="rule", said=RULE)),
    "no line of GitHub's own": (
        1,
        "error connecting to api.github.com",
        OPEN,
        Unanswered,
    ),
}


@pytest.mark.parametrize("answer", ANSWERS)
def test_forge_merge_answers_each_answer_has_its_result(answer: str) -> None:
    code, said, shown, result = ANSWERS[answer]
    ran = subprocess.CompletedProcess(["gh", "pr", "merge"], code, "", said)
    if result is Unanswered:
        with pytest.raises(Unanswered):
            outcome(ran, shown)
        return
    assert outcome(ran, shown) == result
