"""The reach rule of a rebase or a pull in the task's worktree: it moves no branch but the
task's.

With git's `rebase.updateRefs` on, a rebase also moves every other branch that points into the
commits it replays, a branch at a middle commit or at the tip alike (git 2.55.0 in a throwaway
repository, 2026-12-11). So a rebase with `--update-refs`, or with the setting on its own line
(`-c rebase.updateRefs=true`), is refused. On a `git rebase` or `git pull` line, and only there,
the rule asks git for the setting in the command's place, as `git_files.shown` runs git; when it
is on, a rebase with no `--no-update-refs` is refused with the fix to add it, and a pull with no
`--no-rebase` with the fix `git fetch origin`, then `git rebase --no-update-refs origin/BRANCH`,
since `git pull` takes no `--no-update-refs` and `pull.rebase` can make a plain pull rebase. A
rebase that goes on or stops (`--continue`, `--abort`) moves what its start set, and passes.
"""

from types import MappingProxyType

from lem.hooks import git_files

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Mapping

    from lem.hooks.reach_git import Line

SETTING = "rebase.updaterefs"
UPDATE_REFS = "--update-refs"
# The flag of each command that keeps a rebase from moving another branch.
KEEPS = MappingProxyType({"rebase": "--no-update-refs", "pull": "--no-rebase"})
CONTROL = frozenset(
    (
        "--continue",
        "--abort",
        "--skip",
        "--quit",
        "--edit-todo",
        "--show-current-patch",
    )
)
# The values git reads as true for a setting given on the line.
TRUTHS = frozenset(("true", "yes", "on", "1"))
# git config's exit when the setting is not set.
UNSET = 1
SAID = (
    "Lem refused this rebase: `--update-refs`, or `rebase.updateRefs` set on its line, also "
    "moves every other branch that points into the task's commits. Run it with "
    "`--no-update-refs`."
)
FIXES = MappingProxyType(
    {
        "rebase": (
            "Lem refused this rebase: git's setting `rebase.updateRefs` is on for this "
            "repository, so a plain rebase would also move every other branch that points into "
            "the task's commits. Run it again with `--no-update-refs`, as `git rebase "
            "--no-update-refs origin/BRANCH`."
        ),
        "pull": (
            "Lem refused this pull: git's setting `rebase.updateRefs` is on for this repository, "
            "so a pull that rebases would also move every other branch that points into the "
            "task's commits, and `git pull` takes no `--no-update-refs`. Run `git fetch origin`, "
            "then `git rebase --no-update-refs origin/BRANCH`."
        ),
    }
)


def refusal(line: Line, place: str, environ: Mapping[str, str]) -> str | None:
    """Why the rebase or the pull of `line`, which runs in the task's worktree `place`, is
    refused; None for any other command, and when it moves no other branch. OSError when git
    does not answer."""
    fix = FIXES.get(line.sub)
    if fix is None or CONTROL.intersection(line.args):
        return None
    said = configured(line.configs)
    if UPDATE_REFS in line.args or said:
        return SAID
    if KEEPS[line.sub] in line.args or said is False:
        return None
    return fix if asked(place, environ) else None


def configured(configs: tuple[str, ...]) -> bool | None:
    """The setting as the line gives it (`-c rebase.updateRefs=VALUE`), the last one; None
    when the line gives none."""
    said = None
    for setting in configs:
        key, equal, given = setting.partition("=")
        if key.lower() == SETTING:
            said = not equal or given.lower() in TRUTHS
    return said


def asked(place: str, environ: Mapping[str, str]) -> bool:
    """Whether git's setting is on in `place`; OSError when git fails or takes longer than
    `GIT_WAIT`."""
    import subprocess

    asking = ("git", "-C", place, "config", "--type=bool", "--get", SETTING)
    try:
        ran = subprocess.run(
            asking,
            env=git_files.unaimed(environ),
            capture_output=True,
            timeout=git_files.GIT_WAIT,
            check=False,
        )
    except subprocess.SubprocessError as error:
        raise OSError(f"git config in {place}: {error}") from error
    if ran.returncode == UNSET:
        return False
    if ran.returncode:
        stderr = ran.stderr.decode(errors="replace")
        raise OSError(f"git config in {place}: {stderr}")
    return ran.stdout.strip() == b"true"
