"""The write profile of a Codex worker that `lem seat run` starts: read on the whole machine;
write on the task's worktree, its own folder under the common git folder, the common `objects`,
the branch's own ref with its lock and its reflog, `packed-refs` with its lock, the task's folder
and the worker's private temporary folder; no network. The profile goes on the command line only
(`-c`), as the reviewer's `lem_review` does, so Lem writes no file of the developer's Codex
settings.

Measured with codex-cli 0.176.0 and git 2.55.0 (2026-12-11, a throwaway repository with two
linked worktrees): `codex sandbox` and `codex exec` with this profile ran `git add` and `git
commit` in the task's worktree, wrote into the task's folder, and refused a write to the main
checkout's `README.md`, to the second worktree, to another task's folder and to another branch's
ref ("Operation not permitted"). Git takes `packed-refs.lock` at each commit, which says an error
and still exits 0 when it is refused, so the profile grants that one file; a branch whose loose
ref `git pack-refs` removed has no folder for it, and the commit fails ("unable to create
directory"), so Lem makes the folders of the ref and of its reflog before the worker starts
(`prepared`). The task's folder comes from the task's record, never from the brief.

`lem fence` and `lem serial` run a Codex worker's command in the same profile, with the network
on for it alone (`sandboxed`): the worker's environment carries the profile (`ENV`), and the
command they run carries `HELD`, so that a `lem fence` inside it runs at once and takes no place
of its own (`held`). Codex marks a command it runs in its sandbox with `CODEX_SANDBOX`.
"""

from pathlib import Path
from typing import TYPE_CHECKING

import tomlkit

from lem.adapters.git_cli_shell import Shell
from lem.kernel.errors import Refusal
from lem.records.base import Frozen

if TYPE_CHECKING:
    from collections.abc import Mapping

NAME = "lem_worker"
# The worker's profile, as the filesystem table of `filesystem`, in its environment.
ENV = "LEM_WORKER_PROFILE"
# The mark of a command that `lem fence` or `lem serial` runs inside the worker's profile.
HELD = "LEM_WORKER_HELD"
# What Codex sets in the environment of a command it runs in its sandbox.
SANDBOX = "CODEX_SANDBOX"
# The rule of the developer's Codex rules that lets Codex run `lem` outside its sandbox.
RULE = 'prefix_rule(pattern=["lem"], decision="allow")'
# What a commit writes under the common git folder, `{ref}` the branch's full ref name.
COMMON = (
    "objects",
    "{ref}",
    "{ref}.lock",
    "logs/{ref}",
    "packed-refs",
    "packed-refs.lock",
)


class Reach(Frozen, frozen=True, kw_only=True):
    """What a worker may write: the worktree, its own git folder, the common git folder, the
    branch's full ref name, and the task's folder; each an absolute, resolved path."""

    worktree: str
    git_dir: str
    common: str
    ref: str
    task: str

    def writable(self) -> tuple[str, ...]:
        """Each path the profile grants a write to."""
        common = Path(self.common)
        under = (common / name.format(ref=self.ref) for name in COMMON)
        return (self.worktree, self.git_dir, self.task, *map(str, under))


def reach_of(tree: Path, task: Path, environ: Mapping[str, str]) -> Reach:
    """The reach of a worker in the worktree `tree` of the task whose folder is `task`; refused
    when the worktree is on no branch."""
    said = Shell(environ=environ).said(
        tree,
        "rev-parse",
        "--path-format=absolute",
        "--git-dir",
        "--git-common-dir",
        "--symbolic-full-name",
        "HEAD",
    )
    git_dir, common, ref = said.splitlines()
    if not ref.startswith("refs/heads/"):
        raise Refusal(
            "seat-branch",
            f"the task's worktree {tree} is on no branch",
            "check out the task's branch in its worktree before its worker starts",
        )
    return Reach(
        worktree=str(tree.resolve()),
        git_dir=str(Path(git_dir).resolve()),
        common=str(Path(common).resolve()),
        ref=ref,
        task=str(task.resolve()),
    )


def git_folders(tree: Path, environ: Mapping[str, str]) -> tuple[str, str]:
    """The worktree's own git folder and the common git folder of `tree`, each absolute and
    resolved, as `reach_of` reads them: what a reader's shell in `tree` may not write, since
    Claude Code's sandbox writes the common git folder of a linked worktree
    (`seat_command.claude_reach`)."""
    said = Shell(environ=environ).said(
        tree, "rev-parse", "--path-format=absolute", "--git-dir", "--git-common-dir"
    )
    git_dir, common = map(resolved, said.splitlines())
    return git_dir, common


def resolved(folder: str) -> str:
    """A folder git named, absolute and resolved."""
    return str(Path(folder).resolve())


def prepared(reach: Reach) -> Reach:
    """Make the folders of the branch's ref and of its reflog, which a packed ref lacks, so that
    the worker's commit can write them."""
    common = Path(reach.common)
    for path in (common / reach.ref, common / "logs" / reach.ref):
        path.parent.mkdir(parents=True, exist_ok=True)
    return reach


def filesystem(reach: Reach) -> str:
    """The profile's filesystem table, as TOML on one line."""
    table = tomlkit.inline_table()
    table.update(
        {":root": "read", ":tmpdir": "write"} | dict.fromkeys(reach.writable(), "write")
    )
    return table.as_string()


def config(table: str, *, network: bool) -> list[str]:
    """The words that give a Codex command the profile of `table`, with the network on or
    off."""
    words = [
        "-c",
        f'default_permissions="{NAME}"',
        "-c",
        f"permissions.{NAME}.filesystem={table}",
    ]
    if network:
        words.extend(("-c", f"permissions.{NAME}.network.enabled=true"))
    return words


def sandboxed(
    argv: list[str], environ: Mapping[str, str]
) -> tuple[list[str], dict[str, str]]:
    """The command and its environment: in a Codex worker's profile with the network on, and
    marked `HELD`, when a Codex worker started the run and the run is outside its sandbox; else
    as they are."""
    table = environ.get(ENV)
    if not table or environ.get(SANDBOX):
        return argv, dict(environ)
    words = ["codex", "sandbox", "-P", NAME, *config(table, network=True)]
    words.extend(("-C", str(Path.cwd()), "--", *argv))
    return words, {**environ, HELD: "1"}


def held(environ: Mapping[str, str]) -> bool:
    """Whether this run is a command that `lem fence` or `lem serial` runs in a Codex worker's
    profile, which holds the place already; refused inside a Codex worker's own sandbox, where
    no `lem` reaches Lem's home. The `lem` rule did not let the call out: either the call was
    no plain `lem` call, which the rule does not match (`env`, a `NAME=value`, a redirection,
    a `$(...)` or a pipe around it), or the developer's Codex rules lack the rule. This run
    cannot see the command line, so the fix names the plain call first, then the rule."""
    if not environ.get(SANDBOX) or not environ.get(ENV):
        return False
    if environ.get(HELD):
        return True
    raise Refusal(
        "worker-sandbox",
        "this lem runs inside the Codex worker's sandbox, which cannot write Lem's state",
        "run lem as a plain call, which Codex's lem rule matches: no env or NAME=value before"
        " it, and no redirection, $(...) or pipe around it; and the owner's Codex rules hold"
        f" {RULE}, as lem doctor says",
    )
