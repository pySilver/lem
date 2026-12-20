"""`LocalForge`: the `Forge` port over a remote a test holds, `ModelGit` or a `RealRepo`, for
the model level, the journeys and the contract suite (`tests/contract/suites/forge.py`).

It merges the way GitHub does (a squash or a merge commit onto the base, pinned to the head
named), and a test sets what GitHub would do besides: a merge that waits in a queue
(`queue`), a rule that refuses (`refuse`), a merge another hand made (`outside_merge`), a
retarget (`retarget`), a closed pull request (`close`), a pull request GitHub calls conflicting
(`conflicting`), a report that lags behind a merge (`lag`), an edit of the text that fails
(`fail_edits`), a label removed on GitHub (`unlabel`), a request the queue removes (`dequeue`),
and a rule of the base branch that wants the head up to date with the base (`up_to_date`): an
open request whose head lacks the base's head is then `behind`, and its merge is refused in gh's words. The queue merges only the
head it accepted, of a request still open; else it removes the request and says why, as GitHub
does. `merge_calls` counts every merge call, as trial R5 does, `edits` names the pull request
of each edit, and `labels` holds each label made on the repository. The comments of each pull
request's conversation are `notes`, with the picture each one attached in `pictures`, and a post
that fails is `fail_comments`; each comment it posts is by `login`, the account it runs as. An edit
of a comment sets its text and keeps the picture it holds, as GitHub keeps an uploaded picture
whose part of the text the edit gives back; `comment_edits` names each comment edited.

Lem's own close of a pull request with a comment of text only (`close_pull`) posts the comment
(none when it is None) and closes the request, and keeps it in the queue when it was queued: GitHub's docs do not say
that a close alone takes a request out of its merge queue (managing-a-merge-queue, read
2026-12-14), so the fake takes the worst reading; `closes` names each close, and a close that
fails is `fail_closes`. Lem's removal of a request from the queue (`unqueue`: its auto-merge
turned off and its entry removed) takes it out of `waiting`, and `unqueued` names each one.
"""

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Protocol

from msgspec.structs import replace

from lem.kernel import clock
from lem.model.landing.queue_evidence import Event
from lem.ports.faults import Unanswered
from lem.ports.forge_facts import (
    MergeBehind,
    MergeDenied,
    MergeDone,
    MergeMethod,
    MergeOutcome,
    MergeTaken,
    MergeText,
    Pull,
    Repo,
)
from lem.ports.git_facts import Conflict

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from fakes.git import Landed
    from lem.model.landing.autonomous import Label
    from lem.ports.forge_comment import Comment

# What gh says first when GitHub shows the head behind its base and a rule of the base branch
# wants it up to date (gh 2.101.0, `pkg/cmd/pr/merge/merge.go`, `blockedReason`, read
# 2026-11-30).
BEHIND = (
    "X Pull request {name}#{number} is not mergeable: the head branch is not up to date with "
    "the base branch."
)


class Remote(Protocol):
    """What the forge merges through: the remote's branches."""

    def head_of(self, branch: str) -> str | None: ...
    def merge_into(
        self, base: str, head: str, *, method: MergeMethod, message: str
    ) -> Landed | Conflict: ...
    def delete_remote(self, branch: str, expect: str) -> bool: ...
    def holds(self, head: str, commit: str) -> bool: ...


@dataclass
class LocalForge:
    """Pull requests over `remote`, with what GitHub would do set by the test."""

    remote: Remote
    name: str = "owner/project"
    login: str = "lem-test"
    pulls: dict[int, Pull] = field(default_factory=dict)
    bodies: dict[int, str] = field(default_factory=dict)
    merge_calls: list[tuple[int, str]] = field(default_factory=list)
    queue: bool = False
    queue_events: int = 0
    refuse: str | None = None
    up_to_date: bool = False
    fail_edits: bool = False
    lag: int = 0
    lagging: dict[int, tuple[Pull, int]] = field(default_factory=dict)
    waiting: dict[int, tuple[str, MergeMethod, MergeText]] = field(default_factory=dict)
    notes: dict[int, list[Comment]] = field(default_factory=dict)
    pictures: dict[int, tuple[str, str]] = field(default_factory=dict)
    comment_ids: int = 0
    fail_comments: bool = False
    comment_edits: list[int] = field(default_factory=list)
    labels: dict[str, Label] = field(default_factory=dict)
    edits: list[int] = field(default_factory=list)
    closes: list[int] = field(default_factory=list)
    fail_closes: bool = False
    unqueued: list[int] = field(default_factory=list)

    def url(self, number: int) -> str:
        """The address of the pull request `number`."""
        return f"https://github.com/{self.name}/pull/{number}"

    def fresh(self, pull: Pull) -> Pull:
        """An open pull request's head follows its branch on the remote, and under the rule
        `up_to_date` it is behind while its head lacks the base's head."""
        if pull.state != "open":
            return pull
        head = self.remote.head_of(pull.head_ref) or pull.head
        base = self.remote.head_of(pull.base) if self.up_to_date else None
        behind = base is not None and not self.remote.holds(head, base)
        return replace(pull, head=head, behind=behind)

    # ---- the port ----

    def repo(self) -> Repo:
        return Repo(name=self.name, url=f"https://github.com/{self.name}")

    def find_pulls(self, head: str, base: str | None) -> tuple[Pull, ...]:
        return tuple(
            self.fresh(pull)
            for pull in self.pulls.values()
            if pull.head_ref == head and base in {None, pull.base}
        )

    def open_pull(
        self,
        head: str,
        base: str,
        title: str,
        body: str,
        *,
        labels: tuple[Label, ...] = (),
    ) -> Pull:
        sha = self.remote.head_of(head)
        if sha is None:
            raise Unanswered("gh", f"no branch {head} on the remote")
        if any(p.state == "open" and p.head_ref == head for p in self.pulls.values()):
            raise Unanswered("gh", f"a pull request for branch {head} already exists")
        number = len(self.pulls) + 1
        pull = Pull(
            number=number,
            url=self.url(number),
            title=title,
            state="open",
            draft=False,
            author=self.login,
            head=sha,
            head_ref=head,
            base=base,
            mergeable="mergeable",
            body=body,
            labels=self.labelled(labels),
        )
        self.pulls[number] = pull
        self.bodies[number] = body
        return pull

    def draft_pull(self, head: str, base: str, title: str, body: str) -> Pull:
        made = self.open_pull(head, base, title, body)
        self.pulls[made.number] = replace(made, draft=True)
        return self.pull(made.number)

    def ready_pull(self, number: int) -> Pull:
        self.pulls[number] = replace(self.pulls[number], draft=False)
        return self.pull(number)

    def update_pull(
        self,
        number: int,
        title: str | None,
        body: str,
        *,
        labels: tuple[Label, ...] = (),
    ) -> Pull:
        if self.fail_edits:
            raise Unanswered("gh", "HTTP 502: the edit of the pull request failed")
        before = self.pulls[number]
        named = before.title if title is None else title
        added = tuple(n for n in self.labelled(labels) if n not in before.labels)
        self.pulls[number] = replace(
            before, title=named, body=body, labels=(*before.labels, *added)
        )
        self.edits.append(number)
        self.bodies[number] = body
        return self.pull(number)

    def pull(self, number: int) -> Pull:
        if number not in self.pulls:
            raise Unanswered("gh", f"no pull request {number}")
        if number in self.lagging:
            shown, left = self.lagging[number]
            if left > 0:
                self.lagging[number] = (shown, left - 1)
                return shown
            del self.lagging[number]
        return self.fresh(self.pulls[number])

    def merge(
        self,
        number: int,
        expected_head: str,
        method: MergeMethod,
        text: MergeText,
        *,
        at_call: Callable[[], None],
    ) -> MergeOutcome:
        at_call()
        self.merge_calls.append((number, expected_head))
        pull = self.pull(number)
        if pull.state != "open":
            return MergeDenied(kind="rule", said=f"the pull request is {pull.state}")
        if pull.head != expected_head:
            return MergeDenied(kind="tip", said="Head branch was modified")
        if pull.behind:
            return MergeBehind(said=BEHIND.format(name=self.name, number=number))
        if self.refuse is not None:
            return MergeDenied(kind="rule", said=self.refuse)
        if self.queue:
            self.waiting[number] = (expected_head, method, text)
            self.pulls[number] = replace(
                pull,
                queued="the merge queue",
                dequeued=None,
                queue_event=self.event(pull.head),
                queue_entered=None,
            )
            return MergeTaken(queued="the merge queue")
        return self.merged(number, method, text)

    def pulls_into(self, branch: str) -> tuple[Pull, ...]:
        return tuple(
            self.fresh(pull)
            for pull in self.pulls.values()
            if pull.state == "open" and pull.base == branch
        )

    def comments(self, number: int) -> tuple[Comment, ...]:
        if number not in self.pulls:
            raise Unanswered("gh", f"no pull request {number}")
        return tuple(self.notes.get(number, ()))

    def comment(self, number: int, body: str, picture: Path, alt: str) -> None:
        if self.fail_comments:
            raise Unanswered("gh", "HTTP 502: the comment did not post")
        if number not in self.pulls:
            raise Unanswered("gh", f"no pull request {number}")
        if not picture.is_file():
            raise Unanswered("gh", f"no file {picture} to attach")
        # Imported here, not at the top, so that a test that imports the fake starts on a base
        # with no comment in its port and fails on its own assertion.
        from lem.ports.forge_comment import Comment

        self.comment_ids += 1
        self.notes.setdefault(number, []).append(
            Comment(id=self.comment_ids, body=body, author=self.login)
        )
        self.pictures[self.comment_ids] = (str(picture), alt)

    def edit_comment(self, comment_id: int, body: str) -> None:
        for kept in self.notes.values():
            for at, found in enumerate(kept):
                if found.id == comment_id:
                    kept[at] = replace(found, body=body)
                    self.comment_edits.append(comment_id)
                    return
        raise Unanswered("gh", f"HTTP 404: no comment {comment_id}")

    def delete_comment(self, comment_id: int) -> None:
        for kept in self.notes.values():
            for found in kept:
                if found.id == comment_id:
                    kept.remove(found)
                    self.pictures.pop(comment_id, None)
                    return
        raise Unanswered("gh", f"HTTP 404: no comment {comment_id}")

    def signed_in(self) -> str:
        return self.login

    def close_pull(self, number: int, comment: str | None) -> None:
        if self.fail_closes:
            raise Unanswered("gh", "HTTP 502: the close of the pull request failed")
        pull = self.pull(number)
        if pull.state != "open":
            raise Unanswered("gh", f"the pull request {number} is {pull.state}")
        from lem.ports.forge_comment import Comment

        if comment is not None:
            self.comment_ids += 1
            self.notes.setdefault(number, []).append(
                Comment(id=self.comment_ids, body=comment, author=self.login)
            )
        self.pulls[number] = replace(self.pulls[number], state="closed")
        self.closes.append(number)

    def unqueue(self, number: int) -> None:
        pull = self.pull(number)
        self.waiting.pop(number, None)
        self.pulls[number] = replace(pull, queued=None)
        self.unqueued.append(number)

    def delete_ref(self, name: str, expect: str) -> bool:
        if not name.startswith("refs/heads/"):
            raise Unanswered("gh", f"{name} is no full name of a branch")
        return self.remote.delete_remote(name.removeprefix("refs/heads/"), expect)

    # ---- what GitHub does besides ----

    def labelled(self, labels: tuple[Label, ...]) -> tuple[str, ...]:
        """Make each label on the repository, or set it again, as `gh label create --force`
        does, and give their names."""
        for label in labels:
            self.labels[label.name] = label
        return tuple(label.name for label in labels)

    def unlabel(self, number: int, name: str) -> None:
        """Someone removes the label `name` from the pull request on GitHub."""
        pull = self.pulls[number]
        kept = tuple(one for one in pull.labels if one != name)
        self.pulls[number] = replace(pull, labels=kept)

    def merged(self, number: int, method: MergeMethod, text: MergeText) -> MergeOutcome:
        """Merge the pull request now."""
        pull = self.fresh(self.pulls[number])
        # GitHub keeps a given subject as it is (trial-skeleton, 2026-11-25, a real squash);
        # with none, its own is the title and the number.
        subject = text.subject or f"{pull.title} (#{number})"
        message = f"{subject}\n\n{text.body}"
        made = self.remote.merge_into(
            pull.base, pull.head, method=method, message=message
        )
        if isinstance(made, Conflict):
            self.pulls[number] = replace(pull, mergeable="conflicting", queued=None)
            return MergeDenied(kind="base", said="the merge has conflicts")
        self.lagging[number] = (pull, self.lag)
        self.pulls[number] = replace(
            pull,
            state="merged",
            queued=None,
            merge_commit=made.commit,
            merged_head=pull.head,
            base_parent=made.base_parent,
        )
        return MergeDone(
            commit=made.commit, merged_head=pull.head, base_parent=made.base_parent
        )

    def settle(self, number: int) -> MergeOutcome:
        """The queue reaches the pull request: it merges the head it accepted, of a request
        still open; else it removes the request from the queue, and says why."""
        accepted, method, text = self.waiting.pop(number)
        pull = self.fresh(self.pulls[number])
        if pull.state != "open":
            self.dequeue(number, f"the pull request was {pull.state}")
            return MergeDenied(kind="rule", said=f"the pull request is {pull.state}")
        if pull.head != accepted:
            self.dequeue(number, "the head moved after the merge was queued")
            return MergeDenied(kind="tip", said="Head branch was modified")
        return self.merged(number, method, text)

    def event(self, head: str) -> Event:
        """The fake forge's next queue event."""
        self.queue_events += 1
        return Event(id=str(self.queue_events), at=clock.now(), head=head)

    def dequeue(self, number: int, why: str) -> None:
        """The queue removes the pull request, with its reason (a check that failed)."""
        waiting = self.waiting.pop(number, None)
        pull = self.pulls[number]
        self.pulls[number] = replace(
            pull,
            queued=None,
            dequeued=why,
            queue_event=self.event(waiting[0] if waiting else pull.head),
            queue_entered=pull.queue_event if pull.queued else None,
        )

    def outside_merge(self, number: int) -> MergeOutcome:
        """Someone merges the pull request on GitHub."""
        return self.merged(
            number, "squash", MergeText(subject="merged on GitHub", body="")
        )

    def retarget(self, number: int, base: str) -> None:
        """Someone changes the base of the pull request."""
        self.pulls[number] = replace(self.pulls[number], base=base)

    def close(self, number: int) -> None:
        """Someone closes the pull request without a merge."""
        self.pulls[number] = replace(self.pulls[number], state="closed", queued=None)

    def conflicting(self, number: int) -> None:
        """GitHub calls the pull request conflicting at its head."""
        self.pulls[number] = replace(self.pulls[number], mergeable="conflicting")
