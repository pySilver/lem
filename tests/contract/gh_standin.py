"""A stand-in for `gh` on the PATH of a contract test: the words of `gh` that `lem.adapters.
forge_gh` speaks, answered by a `LocalForge` over the test's real origin, in gh's own JSON shapes.

Each call reads the forge from the state file `GH_STANDIN_STATE` names, appends its words to the
file's `calls`, and writes the forge back. It makes no network call. A test starts it as the
module `contract.gh_standin`, through a small launcher on its PATH that puts `tests/` first on
`sys.path` (`test_forge_gh.py`).
"""

import os
import subprocess
import sys
from pathlib import Path

import msgspec

from fakes.forge import LocalForge
from fakes.repo import RealRepo, git_env, run_git
from lem.model.landing.autonomous import Label
from lem.ports.faults import Unanswered
from lem.ports.forge_comment import Comment
from lem.ports.forge_facts import (
    MergeBehind,
    MergeDenied,
    MergeMethod,
    MergeText,
    Pull,
)

# What gh prints after its first line when GitHub shows the head behind its base (gh 2.101.0,
# `pkg/cmd/pr/merge/merge.go`, `canMerge`, read 2026-11-30).
HINTS = (
    "To have the pull request merged after all the requirements have been met, add the "
    "`--auto` flag.\n"
    "To use administrator privileges to immediately merge the pull request, add the "
    "`--admin` flag."
)


class State(msgspec.Struct, kw_only=True):
    """The forge between two calls: its repository, its pull requests, and every call."""

    origin: str
    checkout: str
    teammate: str
    name: str = "owner/project"
    pulls: dict[int, Pull] = {}
    calls: list[list[str]] = []
    # A merge call whose connection is lost before it reaches the forge, or after.
    lose: str | None = None
    # Whether gh has a login for the host: without one, every call says so and exits 4.
    login: bool = True
    queue_events: list[dict[str, object]] = []
    in_queue: bool = False
    # Whether a rule of the base branch wants the head up to date with the base.
    up_to_date: bool = False
    # Whether GitHub stops knowing the repository at the merge call: the call says so, and
    # every call after it loses its connection (`cut`).
    forgets: bool = False
    cut: bool = False
    # The comments of each pull request's conversation, and the last id given.
    notes: dict[int, list[Comment]] = {}
    comment_ids: int = 0
    # Each label made on the repository by `gh label create`, by its name.
    labels: dict[str, Label] = {}


def option(words: list[str], name: str) -> str | None:
    """The value after `name` in `words`, or None."""
    return words[words.index(name) + 1] if name in words else None


def shaped(pull: Pull) -> dict[str, object]:
    """A pull request as `gh pr view --json` prints it."""
    return {
        "number": pull.number,
        "url": pull.url,
        "title": pull.title,
        "body": pull.body,
        "state": pull.state.upper(),
        "isDraft": pull.draft,
        "author": {"login": pull.author} if pull.author else None,
        "headRefOid": pull.head,
        "headRefName": pull.head_ref,
        "baseRefName": pull.base,
        "mergeable": pull.mergeable.upper(),
        "mergeCommit": {"oid": pull.merge_commit} if pull.merge_commit else None,
        "autoMergeRequest": {"enabledBy": "lem"} if pull.queued else None,
        "labels": [{"name": name} for name in pull.labels],
    }


def printed(found: object) -> None:
    """Write `found` as gh does: JSON for a struct or a list, else the text."""
    text = found if isinstance(found, str) else msgspec.json.encode(found).decode()
    sys.stdout.write(f"{text}\n")


def graphql(forge: LocalForge, state: State, words: list[str]) -> object:
    number = int(
        next(word.split("=", 1)[1] for word in words if word.startswith("number="))
    )
    pull = forge.pull(number)
    assert option(words, "--jq") == ".data.repository.pullRequest"
    return {
        **shaped(pull),
        "labels": {"nodes": [{"name": name} for name in pull.labels]},
        "mergeStateStatus": "BEHIND" if pull.behind else "CLEAN",
        "mergeQueueEntry": {
            "__typename": "MergeQueueEntry",
            "id": "queue-entry",
            "createdAt": "2026-11-25T11:00:00Z",
            "head": {"oid": pull.head},
        }
        if state.in_queue
        else None,
        "timelineItems": {"nodes": state.queue_events[-2:]},
    }


def api_path(words: list[str]) -> str:
    """The path of a call of `gh api`, the first word after its options that names a
    repository; none for a call of GraphQL."""
    return next((word for word in words[1:] if word.startswith("repos/")), "")


def commented(forge: LocalForge, words: list[str]) -> object:
    """What gh prints for the comments of a pull request's conversation: the list, page by
    page as `--slurp` gives it, nothing for a delete, or the comment for an edit
    (`--method PATCH` with `-F body=@-`, its text on standard input)."""
    path = api_path(words)
    method = option(words, "--method")
    if method == "DELETE":
        forge.delete_comment(int(path.rsplit("/", 1)[-1]))
        return ""
    if method == "PATCH":
        comment_id = int(path.rsplit("/", 1)[-1])
        assert option(words, "-F") == "body=@-"
        forge.edit_comment(comment_id, sys.stdin.read())
        return {"id": comment_id}
    number = int(path.split("/issues/", 1)[1].split("/", 1)[0])
    return [
        [
            {"id": one.id, "body": one.body, "user": {"login": one.author}}
            for one in forge.comments(number)
        ]
    ]


def posted(forge: LocalForge, number: int, words: list[str]) -> object:
    """What gh prints for `pr comment`: the comment's text, with the picture `--attach` names
    appended at its end, as gh does with an attachment the text does not name; with no
    picture, the text alone, which the comments list as the forge's own login gives it."""
    attached = option(words, "--attach")
    if attached is None:
        forge.comment_ids += 1
        said = Comment(id=forge.comment_ids, body=body_of(words), author=forge.login)
        forge.notes.setdefault(number, []).append(said)
        return forge.url(number)
    picture, _, alt = attached.partition("#")
    shown = f"![{alt}](https://github.com/user-attachments/assets/{Path(picture).name})"
    body = f"{body_of(words)}\n\n{shown}"
    forge.comment(number, body, Path(picture), alt)
    return forge.url(number)


def outside(forge: LocalForge, state: State, words: list[str]) -> object:
    """What gh prints for `repo view` and for `api`: a pull request's `commits`, GitHub's
    total, which no list caps, or a commit's first parent."""
    if words[:2] == ["api", "graphql"]:
        return graphql(forge, state, words)
    if "/pulls/" in words[1]:
        requested = words[1].split("/pulls/", 1)[1]
        number = int(requested.split("/", 1)[0])
        pull = forge.pull(number)
        if "--slurp" in words:
            commits = run_git(Path(state.origin), "rev-list", "--reverse", span(pull))
            return [[git_commit(state, sha) for sha in commits.splitlines()]]
        return counted(state, pull)
    if words[0] == "repo":
        if option(words, "--jq") == ".nameWithOwner":
            return state.name
        return {"nameWithOwner": state.name, "url": f"https://github.com/{state.name}"}
    return commit_answer(state, words)


def commit_answer(state: State, words: list[str]) -> object:
    """One commit as JSON, or its first parent when gh selects it."""
    sha = words[1].rsplit("/", 1)[-1]
    if "--jq" not in words:
        return git_commit(state, sha)
    ran = subprocess.run(
        ["git", "-C", state.origin, "rev-parse", f"{sha}^1"],
        capture_output=True,
        text=True,
        env=git_env(),
        check=True,
    )
    return ran.stdout.strip()


def options(words: list[str], name: str) -> list[str]:
    """Each value after `name` in `words`."""
    return [words[at + 1] for at, word in enumerate(words[:-1]) if word == name]


def labels_of(state: State, words: list[str], flag: str) -> tuple[Label, ...]:
    """The labels a call gives with `flag`; one the repository does not have fails, as
    GitHub's answer to gh does."""
    names = options(words, flag)
    missing = [name for name in names if name not in state.labels]
    if missing:
        raise Unanswered("gh", f"could not add label: '{missing[0]}' not found")
    return tuple(state.labels[name] for name in names)


def labelled(state: State, words: list[str]) -> str:
    """What gh does for `label create NAME`: make the label, or with `--force` set the one
    that is there again; without it, one that is there fails."""
    name = words[2]
    if name in state.labels and "--force" not in words:
        raise Unanswered("gh", f'label with name "{name}" already exists')
    state.labels[name] = Label(
        name=name,
        color=option(words, "--color") or "",
        description=option(words, "--description") or "",
    )
    return ""


def body_of(words: list[str]) -> str:
    """The text a call gives: on standard input with `--body-file -`, as the adapter sends
    it, else after `--body`."""
    if option(words, "--body-file") == "-":
        return sys.stdin.read()
    return option(words, "--body") or ""


def span(pull: Pull) -> str:
    return f"{pull.base_parent or f'refs/heads/{pull.base}'}..{pull.head}"


def git_commit(state: State, sha: str) -> dict[str, object]:
    commit = run_git(
        Path(state.origin), "show", "-s", "--format=%an%x00%ae%x00%aI%x00%P%x00%B", sha
    )
    name, email, date, parents, message = commit.split("\0", 4)
    return {
        "sha": sha,
        "parents": [{"sha": parent} for parent in parents.split()],
        "commit": {
            "author": {"name": name, "email": email, "date": date},
            "message": message,
        },
    }


def counted(state: State, pull: Pull) -> int:
    """How many commits the pull request's head holds that its base lacks."""
    ran = subprocess.run(
        [
            "git",
            "-C",
            state.origin,
            "rev-list",
            "--count",
            span(pull),
        ],
        capture_output=True,
        text=True,
        env=git_env(),
        check=True,
    )
    return int(ran.stdout.strip())


def listed(forge: LocalForge, state: State, words: list[str]) -> object:
    """What gh prints for `pr list` and `pr create`."""
    if words[1] == "list":
        base = option(words, "--base")
        if option(words, "--state") == "open" and base and not option(words, "--head"):
            return [shaped(pull) for pull in forge.pulls_into(base)]
        found = forge.find_pulls(option(words, "--head") or "", option(words, "--base"))
        return [shaped(pull) for pull in found]
    head, base = option(words, "--head") or "", option(words, "--base") or ""
    title = option(words, "--title") or ""
    if "--draft" in words:
        return forge.draft_pull(head, base, title, body_of(words)).url
    given = labels_of(state, words, "--label")
    return forge.open_pull(head, base, title, body_of(words), labels=given).url


def merged(forge: LocalForge, state: State, number: int, words: list[str]) -> object:
    """What gh prints for `pr merge`: nothing, or GitHub's refusal on its errors."""
    methods: dict[str, MergeMethod] = {
        "--squash": "squash",
        "--rebase": "rebase",
        "--merge": "merge",
    }
    chosen = [methods[word] for word in words if word in methods]
    method: MergeMethod = chosen[0] if chosen else "merge"
    subject, body = option(words, "--subject") or "", body_of(words)
    head = option(words, "--match-head-commit") or ""
    if state.lose == "before":
        raise Unanswered("gh", "error connecting to api.github.com")
    if state.forgets:
        state.cut = True
        raise Unanswered("gh", f"GraphQL: {unresolved(state.name)} (repository)")
    # The adapter counted already, right before it ran this `gh pr merge`.
    outcome = forge.merge(
        number,
        head,
        method,
        MergeText(subject=subject, body=body),
        at_call=lambda: None,
    )
    if state.lose == "after":
        raise Unanswered("gh", "read tcp: connection reset by peer")
    if isinstance(outcome, MergeBehind):
        raise Unanswered("gh", f"{outcome.said}\n{HINTS}")
    if isinstance(outcome, MergeDenied):
        raise Unanswered("gh", f"GraphQL: {outcome.said}")
    return ""


def aimed(state: State, words: list[str]) -> None:
    """Refuse a call that names another repository than the test's, as gh would find none."""
    named = option(words, "--repo") or (
        words[2] if words[:2] == ["repo", "view"] else None
    )
    if words[:2] == ["api", "graphql"]:
        fields = dict(word.split("=", 1) for word in words[2:] if "=" in word)
        named = f"{fields.get('owner')}/{fields.get('repo')}"
    elif words[0] == "api":
        named = "/".join(api_path(words).removeprefix("repos/").split("/")[:2])
    if named != state.name:
        raise Unanswered("gh", unresolved(named))


def unresolved(named: str | None) -> str:
    """What GitHub says of a repository it does not know."""
    return f"Could not resolve to a Repository with the name '{named}'."


def answered(forge: LocalForge, state: State, words: list[str]) -> object:
    """What gh prints for `words`."""
    if state.cut:
        raise Unanswered("gh", "error connecting to api.github.com")
    if words[:2] == ["api", "user"]:
        return forge.signed_in()
    aimed(state, words)
    if words[0] == "api" and "/issues/" in api_path(words):
        return commented(forge, words)
    if words[0] in {"repo", "api"}:
        return outside(forge, state, words)
    if words[0] == "label":
        return labelled(state, words)
    if words[1] in {"list", "create"}:
        return listed(forge, state, words)
    return one_pull(forge, state, int(words[2]), words)


def one_pull(forge: LocalForge, state: State, number: int, words: list[str]) -> object:
    """What gh prints for a call of `gh pr` on the pull request `number`."""
    if words[1] == "view":
        pull = forge.pull(number)
        commits = option(words, "--json") == "commits"
        return counted(state, pull) if commits else shaped(pull)
    if words[1] == "ready":
        return forge.ready_pull(number).url
    if words[1] == "edit":
        given = labels_of(state, words, "--add-label")
        title = option(words, "--title")
        return forge.update_pull(number, title, body_of(words), labels=given).url
    if words[1] == "merge":
        return merged(forge, state, number, words)
    if words[1] == "comment":
        return posted(forge, number, words)
    if words[1] == "close":
        forge.close_pull(number, None)
        return ""
    raise Unanswered("gh", f"unknown command {' '.join(words)}")


def main(words: list[str]) -> int:
    """Answer one call of gh, and keep the forge for the next."""
    path = Path(os.environ["GH_STANDIN_STATE"])
    state = msgspec.json.decode(path.read_bytes(), type=State)
    state.calls.append(words)
    if not state.login:
        sys.stderr.write("To get started with GitHub CLI, please run:  gh auth login\n")
        path.write_bytes(msgspec.json.encode(state))
        return 4
    repo = RealRepo(
        origin=Path(state.origin),
        checkout=Path(state.checkout),
        teammate=Path(state.teammate),
        branch="main",
    )
    forge = LocalForge(
        remote=repo,
        name=state.name,
        pulls=dict(state.pulls),
        up_to_date=state.up_to_date,
        notes={number: list(kept) for number, kept in state.notes.items()},
        comment_ids=state.comment_ids,
    )
    try:
        printed(answered(forge, state, words))
        code = 0
    except Unanswered as error:
        sys.stderr.write(f"{error.said}\n")
        code = 1
    state.pulls = forge.pulls
    state.notes = forge.notes
    state.comment_ids = forge.comment_ids
    path.write_bytes(msgspec.json.encode(state))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
