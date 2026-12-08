"""What the landing says when git refuses the push of a task's branch (`propose_push.sent`).

The lease's refusal names what origin holds now. Any other holds each line git said, the words
of the project's pre-push hook among them, and tells the owner what they say: a push that fails
with no hook (the credentials, the network, a rule of the forge) gives the same refusal, so its
fix holds there too. The lease is told by the refusal's `lease`, since a hook's words may begin
as the lease's do.
"""

from typing import TYPE_CHECKING

from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.ports.git_facts import GitRefused


def refused(branch: str, slug: str, made: GitRefused) -> Refusal:
    """The refusal of the push of `branch` that git refused as `made` says."""
    why = f"git refused the push of {branch}: {made.said}"
    if made.lease:
        return Refusal(
            "git-refused", why, f"lem land next {slug} names what origin holds now"
        )
    return Refusal(
        "git-refused",
        why,
        (
            "tell the owner what git said, with the words of the project's pre-push hook "
            "among them; Lem never skips that hook. When the hook reads each commit of the "
            f"push, as a secret scan does, what it found must leave each commit of {branch} "
            "that holds it, not only the last one: a change of the task's own commits that "
            "origin does not have yet. A false finding is repaired in the hook's own "
            "settings. When no hook refused, the cause is the credentials, the network or a "
            f"rule of the forge. Once the cause is gone, lem land next {slug} names the step "
            "again"
        ),
    )
