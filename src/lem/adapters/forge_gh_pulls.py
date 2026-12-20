"""The pull requests of the `Forge` port through `gh` (`ForgePulls`), and the delete of a branch's
copy with a lease (`ForgeRefs`).

A text goes to `gh` on its standard input (`--body-file -`), never as an argument, whatever its
length. A label goes on at the create (`--label`) or the edit (`--add-label`), after its make on the
repository (`forge_gh_labels.made`). A merge pins the head it names (`--match-head-commit`), and its
answer is read back from the forge: merged, taken by a queue, refused for a head behind its base, or
refused in GitHub's words; a rebase merge's base is the commit before the first one it replayed. A
merge call that GitHub answers with no such repository is that refusal at once, with no read after
it that could lose the answer. The copy of a branch is deleted by a push with a lease on the commit
named, so a push that came in between stops it.
"""

from typing import TYPE_CHECKING

import msgspec

from lem.adapters import forge_gh_history, forge_gh_labels, forge_gh_origin
from lem.adapters.forge_gh_shell import (
    FIELDS,
    JSON,
    PR,
    Gh,
    GhPull,
    cleaned,
    last_words,
    packet,
)
from lem.adapters.git_cli_shell import QUIET, Shell
from lem.ports.faults import Unanswered
from lem.ports.forge_facts import MergeBehind, MergeDenied, MergeDone, MergeTaken, Repo

if TYPE_CHECKING:
    import subprocess
    from collections.abc import Callable

    from lem.model.landing.autonomous import Label
    from lem.ports.forge import Forge
    from lem.ports.forge_facts import MergeMethod, MergeOutcome, MergeText, Pull

BODY = ("--body-file", "-")
# How many open pull requests into one branch `pulls_into` reads; that many is a fault, so that
# none is missed. A guess: a feature's branch takes a few parts at a time.
INTO_LIMIT = 500
# What only GitHub's own answer to a merge says: its API's refusal, in its words.
GITHUBS = (
    "graphql:",
    "head branch was modified",
    "not mergeable",
    "merge conflict",
    "protected branch",
    "required status",
    "review is required",
)
# What gh says before its merge call when GitHub shows the head behind its base and a rule of
# the base branch wants it up to date: "Pull request OWNER/NAME#N is not mergeable: the head
# branch is not up to date with the base branch.", then a line on `--auto` and a line on
# `--admin` (gh 2.101.0, `pkg/cmd/pr/merge/merge.go`, `blockedReason` and `canMerge`, read
# 2026-11-30): so GitHub's words are not the last line gh prints. Its first line holds "not
# mergeable", one of `GITHUBS`.
BEHIND = "the head branch is not up to date with the base branch"


class Existing(Gh):
    """The pull requests, and the merge."""

    def repo(self) -> Repo:
        said = self.said("repo", "view", self.named(), JSON, "nameWithOwner,url")
        found = msgspec.json.decode(said)
        return Repo(name=found["nameWithOwner"], url=found["url"])

    def find_pulls(self, head: str, base: str | None) -> tuple[Pull, ...]:
        chosen = ("--base", base) if base else ()
        said = self.said(
            PR, "list", "--head", head, *chosen, "--state", "all", JSON, FIELDS
        )
        found = msgspec.json.decode(said, type=list[GhPull])
        return tuple(self.pull_of(pull) for pull in found if pull.head_ref_name == head)

    def update_pull(
        self,
        number: int,
        title: str | None,
        body: str,
        *,
        labels: tuple[Label, ...] = (),
    ) -> Pull:
        forge_gh_labels.made(self, labels)
        named = () if title is None else ("--title", title)
        words = (*named, *forge_gh_labels.flags("--add-label", labels), *BODY)
        self.said(PR, "edit", str(number), *words, given=body)
        return self.pull(number)

    def pull(self, number: int) -> Pull:
        read = packet(self, number)
        shown = self.pull_of(read, depth=None)
        if shown.state != "merged" or shown.merge_commit is None:
            return shown
        parent = forge_gh_history.parent(self, read, shown.merge_commit)
        return msgspec.structs.replace(shown, base_parent=parent)

    def merge(
        self,
        number: int,
        expected_head: str,
        method: MergeMethod,
        text: MergeText,
        *,
        at_call: Callable[[], None],
    ) -> MergeOutcome:
        pinned = ("--match-head-commit", expected_head, f"--{method}")
        replayed = self.commits(number) if method == "rebase" else 1
        words = (*pinned, "--subject", text.subject, *BODY)
        called = (PR, "merge", str(number), *words)
        at_call()
        ran = self.tried(*called, given=text.body)
        if ran.returncode and forge_gh_origin.unknown(ran):
            raise forge_gh_origin.unknown_repo(self.checkout, self.named())
        return outcome(ran, self.viewed(number, replayed))


class Refs(Gh):
    """The forge's copy of a task branch, deleted only at the commit named, and the open pull
    requests into a branch."""

    def pulls_into(self, branch: str) -> tuple[Pull, ...]:
        words = ("--base", branch, "--state", "open", "--limit", str(INTO_LIMIT))
        said = self.said(PR, "list", *words, JSON, FIELDS)
        found = msgspec.json.decode(said, type=list[GhPull])
        if len(found) >= INTO_LIMIT:
            why = f"{branch} has {INTO_LIMIT} open pull requests or more into it"
            raise Unanswered("gh", f"{why}: Lem reads them all or none")
        return tuple(self.pull_of(pull) for pull in found)

    def delete_ref(self, name: str, expect: str) -> bool:
        lease = f"--force-with-lease={name}:{expect}"
        git = Shell(environ=cleaned(self.environ))
        ran = git.tried(self.checkout, "push", QUIET, lease, "origin", f":{name}")
        return not ran.returncode


def number_of(made: str) -> int:
    """The number of the pull request whose address `gh pr create` printed last."""
    lines = made.strip().splitlines() or [""]
    address = lines[-1].rstrip("/")
    number = address.rsplit("/", 1)[-1]
    if not number.isdigit():
        raise Unanswered(
            "gh", f"gh pr create printed no pull request address: {made!r}"
        )
    return int(number)


def outcome(ran: subprocess.CompletedProcess[str], found: Pull) -> MergeOutcome:
    """What a merge call did, from the pull request as the forge shows it after it."""
    if ran.returncode and found.state != "merged":
        return denied(ran)
    if found.merge_commit and found.merged_head and found.base_parent:
        return MergeDone(
            commit=found.merge_commit,
            merged_head=found.merged_head,
            base_parent=found.base_parent,
        )
    return MergeTaken(queued=found.queued or "GitHub took the merge and has not merged")


def denied(ran: subprocess.CompletedProcess[str]) -> MergeDenied | MergeBehind:
    """Read GitHub's merge refusal before gh's hints: a stale or moved head, a base that cannot
    take it, or a branch rule. A timeout or lost connection says nothing of the merge. Return
    `Unanswered` and keep the intent for reconciliation.
    """
    said = githubs_line(ran)
    if said is None:
        raise Unanswered("gh", last_words(ran))
    lowered = said.lower()
    if BEHIND in lowered:
        return MergeBehind(said=said)
    if "head" in lowered and "modified" in lowered:
        return MergeDenied(kind="tip", said=said)
    if "conflict" in lowered:
        return MergeDenied(kind="base", said=said)
    return MergeDenied(kind="rule", said=said)


def githubs_line(ran: subprocess.CompletedProcess[str]) -> str | None:
    """The first line of gh's output that holds GitHub's own words of a refusal, or None."""
    for line in (ran.stderr or ran.stdout).strip().splitlines():
        lowered = line.lower()
        if any(mark in lowered for mark in GITHUBS):
            return line.strip()
    return None


def after_merge(forge: Forge, number: int, done: MergeDone) -> Pull:
    """Read the destination and use the call's evidence when GitHub shows the same merge."""
    if isinstance(forge, Pulls):
        pull = forge.pull_of(packet(forge, number), depth=None)
        same = (pull.merge_commit, pull.merged_head) == (done.commit, done.merged_head)
        if pull.state != "merged" or same:
            return pull
    return forge.pull(number)


type Text = tuple[str, str]
type Flags = tuple[str, ...]


class Pulls(Existing):
    """Create the draft or the proposal, then read it back from GitHub."""

    def open_pull(
        self,
        head: str,
        base: str,
        title: str,
        body: str,
        *,
        labels: tuple[Label, ...] = (),
    ) -> Pull:
        forge_gh_labels.made(self, labels)
        flags = forge_gh_labels.flags("--label", labels)
        return self.created(head, base, (title, body), flags)

    def draft_pull(self, head: str, base: str, title: str, body: str) -> Pull:
        return self.created(head, base, (title, body), ("--draft",))

    def created(self, head: str, base: str, text: Text, flags: Flags) -> Pull:
        """Read back the pull request that GitHub opened."""
        title, body = text
        refs = ("--head", head, "--base", base)
        words = ("--title", title, *flags, *BODY)
        made = self.said(PR, "create", *refs, *words, given=body)
        return self.pull(number_of(made))

    def ready_pull(self, number: int) -> Pull:
        self.said(PR, "ready", str(number))
        return self.pull(number)
