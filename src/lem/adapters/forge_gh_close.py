"""The end of a pull request with no merge through `gh` (`ForgeEnds`): its removal from the merge
queue and its close with a comment of text only, which a start again takes.

The removal reads the request's node id, its auto-merge and its entry in the merge queue in one
GraphQL call, then turns its auto-merge off (`disablePullRequestAutoMerge`, whose input is the
request's id as `pullRequestId`) and removes it from the queue (`dequeuePullRequest`, whose
input `id` is "the ID of the pull request to be dequeued"; GitHub's GraphQL reference, "Pulls",
the inputs `DisablePullRequestAutoMergeInput` and `DequeuePullRequestInput`, read 2026-12-14),
each only where GitHub shows it, so that no act is sent for a state the request is not in: the
request is read again after its auto-merge is off, since no page read says whether that act takes
its entry in the queue too. The caller reads the request back (`pull`) to see it out of the
queue.

The close reads the request first and posts nothing on one that is not open; then the comment
goes to `gh pr comment` on its standard input (`--body-file -`), as every text of this adapter
goes, and `gh pr close` closes the request. With no comment, only the close runs: a start again
cut between the two calls finds its comment on the request, and its run again posts no second
one.
"""

import msgspec

from lem.adapters import forge_gh_json
from lem.adapters.forge_gh_shell import PR, Gh, packet
from lem.ports.faults import Unanswered

API = "api"
GRAPHQL = "graphql"
FOUND = """query($owner: String!, $repo: String!, $number: Int!) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      id
      autoMergeRequest { enabledAt }
      mergeQueueEntry { id }
    }
  }
}"""
AUTO_MERGE_OFF = """mutation($id: ID!) {
  disablePullRequestAutoMerge(input: {pullRequestId: $id}) { clientMutationId }
}"""
DEQUEUED = """mutation($id: ID!) {
  dequeuePullRequest(input: {id: $id}) { clientMutationId }
}"""
# A field of a GraphQL call as gh sends it, a string (`gh api --help`).
FIELD = "-f"
OPEN = "OPEN"


class Queued(msgspec.Struct, frozen=True, rename="camel"):
    """A pull request as the removal reads it: its node id, and its auto-merge and its entry in
    the merge queue when GitHub shows them."""

    id: str
    auto_merge_request: dict[str, object] | None = None
    merge_queue_entry: dict[str, object] | None = None


class Closes(Gh):
    """The removal of a pull request from the merge queue, and its close with a comment."""

    def unqueue(self, number: int) -> None:
        found = queued_of(self, number)
        if found.auto_merge_request is not None:
            mutated(self, AUTO_MERGE_OFF, found.id)
            found = queued_of(self, number)
        if found.merge_queue_entry is not None:
            mutated(self, DEQUEUED, found.id)

    def close_pull(self, number: int, comment: str | None) -> None:
        state = packet(self, number).state
        if state != OPEN:
            raise Unanswered("gh", f"the pull request {number} is {state.lower()}")
        if comment is not None:
            self.said(PR, "comment", str(number), "--body-file", "-", given=comment)
        self.said(PR, "close", str(number))


def queued_of(gh: Gh, number: int) -> Queued:
    """The pull request `number`'s node id, auto-merge and entry in the merge queue."""
    owner, repo = gh.named().split("/", 1)
    where = (FIELD, f"owner={owner}", FIELD, f"repo={repo}")
    which = ("-F", f"number={number}", "--jq", ".data.repository.pullRequest")
    said = gh.said(
        API,
        GRAPHQL,
        *asked(FOUND),
        *where,
        *which,
    )
    return forge_gh_json.decoded(said, Queued, f"pull request {number}")


def mutated(gh: Gh, mutation: str, node: str) -> None:
    """GitHub's `mutation` on the pull request whose node id is `node`."""
    gh.said(API, GRAPHQL, *asked(mutation), FIELD, f"id={node}")


def asked(query: str) -> tuple[str, str]:
    """The field of a GraphQL call that holds its query."""
    return FIELD, f"query={query}"
