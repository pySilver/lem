"""The PATH a Codex agent searches for `lem`. A hook gets the process's own environment, while
the shell tool applies `shell_environment_policy` and starts the user's shell, whose login files
can change PATH again (codex-cli rust-v0.176.1, read through ctx7 on 2026-12-11). On a Mac mini
the hook found Homebrew's `lem` and the shell the checkout's (codex-cli 0.177.1, 2026-12-11).
So the hook starts the shell as Codex does and reads its PATH.

The system, user, project and managed settings apply in that order. Only a trusted project's
files may give the shell variables, and the trust of the folder, the project's root and the main
checkout decides in that order (`decision_for_dir` in `codex-rs/config/src/loader/mod.rs`,
rust-v0.176.1, read through ctx7 on 2026-12-12). The hook can run even in an untrusted clone.

The answer is None for a policy the hook cannot follow, a profile, custom project markers, a
failed read, or a shell that fails, times out or prints no mark. The hook cannot see command line
overrides or settings from a device profile or the cloud.
"""

import os
import sys

from lem.hooks import raw, where

TYPE_CHECKING = False
if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping

# One table of Codex's settings, as `tomllib` reads it.
type Table = dict[str, object]
# The variables of an environment.
type Environ = dict[str, str]

POLICY = "shell_environment_policy"
# The keys of a policy whose effect on the PATH is known: `set` puts each variable it names,
# `inherit = "all"` keeps the whole environment, and `ignore_default_excludes` drops only the
# names with KEY, SECRET or TOKEN in them.
KNOWN = frozenset(("set", "inherit", "ignore_default_excludes"))
# Keys of the settings that change what the hook would read: a profile's own file, and other
# markers of a project's root than `.git`.
UNREAD = ("profile", "project_root_markers")
SYSTEM = "/etc/codex"
PROJECT = ".codex/config.toml"
MARKER = ".git"
# The shells Codex runs as the user's own; any other login shell (fish) gets zsh or bash.
POSIX = frozenset(("zsh", "bash", "sh"))
# The words before the PATH in the shell's output, so that a startup file that prints is no
# PATH.
MARK = "lem-agent-path:"
# How long the shell may take, in seconds: a guess, inside the 5 seconds the plugin's
# `hooks/codex.json` gives the hook.
WAIT = 2.0


def agent_environ(environ: Mapping[str, str], cwd: str) -> Environ | None:
    """`environ` with the variables, the PATH among them, that a Codex agent's shell command
    in `cwd` gets; None when the hook cannot know that PATH."""
    try:
        settings = merged(layers(environ, cwd))
    except OSError, ValueError:
        return None
    given = known_set(settings)
    shell = shell_of(environ)
    if given is None or shell is None:
        return None
    sent = {**environ, **given}
    path = shell_path((shell, login_flag(settings)), sent)
    return None if path is None else {**sent, "PATH": path}


def layers(environ: Mapping[str, str], cwd: str) -> list[Table]:
    """The tables of Codex's settings for a session in `cwd` that a hook can see, lowest first;
    OSError or ValueError when one does not read, or when one names what the hook does not
    read."""
    user = user_file(environ)
    outer = [table(f"{SYSTEM}/config.toml"), table(user)]
    managed = table(f"{SYSTEM}/managed_config.toml")
    if any(key in found for found in (*outer, managed) for key in UNREAD):
        raise ValueError("the settings name a profile or project markers")
    projects = merged((*outer, managed)).get("projects", {})
    return [*outer, *project_layers(cwd, projects, user), managed]


def project_layers(cwd: str, projects: object, user: str) -> list[Table]:
    """The tables of each project file from the project's root down to `cwd` that the owner
    trusts by `projects`, but the user's own file `user` where a folder holds it."""
    own = os.path.realpath(user)
    root = root_of(cwd) or cwd
    return [
        table(path)
        for folder, path in project_files(cwd, root)
        if os.path.realpath(path) != own and trusted(projects, folder, root)
    ]


def trusted(projects: object, folder: str, root: str) -> bool:
    """Whether the owner trusts the project settings in `folder`: the first entry of
    `projects` that names `folder`, then the project's root `root`, then the main checkout of
    its repository, each by its real path and then as written, decides; with none, it is not
    trusted."""
    if not isinstance(projects, dict):
        return False
    places = [folder, root, where.checkout_of(root) or root]
    keys = [key for place in places for key in (os.path.realpath(place), place)]
    entries = [projects.get(key) for key in keys]
    decided = [entry for entry in entries if isinstance(entry, dict)]
    levels = [entry["trust_level"] for entry in decided if "trust_level" in entry]
    return bool(levels) and levels[0] == "trusted"


def login_flag(settings: Table) -> str:
    """The flag that starts the agent's shell: `-lc`, a login shell, or `-c` where the settings
    say `allow_login_shell = false`."""
    return "-c" if settings.get("allow_login_shell") is False else "-lc"


def user_file(environ: Mapping[str, str]) -> str:
    """The user's settings file of Codex: `config.toml` in `CODEX_HOME`, else in `~/.codex`."""
    home = environ.get("CODEX_HOME") or f"{environ.get('HOME', '')}/.codex"
    return f"{home}/config.toml"


def table(path: str) -> Table:
    """The TOML table of the file `path`; an empty one where no such file is; OSError or
    ValueError when it does not read."""
    import tomllib

    try:
        body = raw.read_bytes(path)
    except FileNotFoundError, NotADirectoryError:
        return {}
    return tomllib.loads(body.decode())


def project_files(cwd: str, root: str) -> list[tuple[str, str]]:
    """Each folder from the project's root `root` down to `cwd`, with its
    `.codex/config.toml`: the root is the nearest folder at or above `cwd` that holds `.git`,
    else `cwd` alone."""
    folders = [cwd]
    while folders[-1] not in {root, "/"}:
        folders.append(where.parent(folders[-1]))
    return [(folder, f"{folder}/{PROJECT}") for folder in reversed(folders)]


def root_of(cwd: str) -> str | None:
    """The nearest folder at or above `cwd` that holds `.git`; None when none does."""
    folder = cwd
    while not os.access(f"{folder}/{MARKER}", os.F_OK):
        if folder == "/":
            return None
        folder = where.parent(folder)
    return folder


def merged(tables: Iterable[Table]) -> Table:
    """The tables, each over the ones before it."""
    found: Table = {}
    for each in tables:
        found = over(found, each)
    return found


def over(base: Table, top: Table) -> Table:
    """`top` over `base`: a table that both hold is merged the same way, any other value of
    `top` replaces the one of `base`."""
    joined = dict(base)
    for key, word in top.items():
        below = joined.get(key)
        if isinstance(below, dict) and isinstance(word, dict):
            joined[key] = over(below, word)
        else:
            joined[key] = word
    return joined


def known_set(settings: Table) -> dict[str, str] | None:
    """The variables that the policy of `settings` puts over the hook's environment; None when
    the policy does more than that."""
    policy = settings.get(POLICY, {})
    if not isinstance(policy, dict) or not set(policy) <= KNOWN:
        return None
    given = policy.get("set", {})
    if policy.get("inherit", "all") != "all" or not isinstance(given, dict):
        return None
    if not all(isinstance(word, str) for word in given.values()):
        return None
    return {str(name): str(word) for name, word in given.items()}


def shell_of(environ: Mapping[str, str]) -> str | None:
    """The shell that Codex runs the agent's commands in: the user's login shell when Codex
    runs it, else zsh, then bash (bash first off a Mac), found on the PATH of `environ` or in
    `/bin`; None when there is none."""
    import pwd
    import shutil

    login = pwd.getpwuid(os.getuid()).pw_shell
    name = login.rpartition("/")[2]
    if name in POSIX and os.access(login, os.X_OK):
        return login
    names = ("zsh", "bash") if sys.platform == "darwin" else ("bash", "zsh")
    path = environ.get("PATH", "")
    found = (
        shutil.which(each, path=path) or shutil.which(each, path="/bin")
        for each in names
    )
    return next((shell for shell in found if shell), None)


def shell_path(started: tuple[str, str], environ: Environ) -> str | None:
    """The PATH that the shell prints, started as `started` names it (the shell and its `-lc`
    or `-c`) with `environ`, in this process's folder; None when it fails, takes longer than
    `WAIT` or prints no mark."""
    import subprocess

    script = f"printf '\\n%s%s\\n' '{MARK}' \"$PATH\""
    try:
        ran = subprocess.run(
            (*started, script),
            env=environ,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            timeout=WAIT,
            check=True,
        )
    except OSError, subprocess.SubprocessError:
        return None
    _, mark, after = ran.stdout.decode(errors="replace").rpartition(MARK)
    path = after.partition("\n")[0]
    return path if mark and path else None
