"""`scripts/release.py`, on real git in a throwaway repository with a bare origin and a bare tap,
a simulated GitHub, and stubs first on `PATH` for `uv`, `lem` and `curl`, and for the checkout's
`.venv/bin/python`, which takes the place of the test entry and of `move_before.py`. No case
reaches GitHub or the network: the simulated `gh` keeps its pull requests in a file, merges one
with a real squash onto the bare origin's `main`, and clones the bare tap.

Origin refuses each push of `main`, as a protected `main` does, so only the simulated merge moves
it, and it logs each refused push. The repository holds the release `v0.4.32`, then three commits
and an untracked file `amp`. Each stub appends its call to a file the case reads, so a case sees
which steps ran and in which order.
"""

import hashlib
import json
import os
import stat
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest

from fakes.repo import git_env, run_git, write

if TYPE_CHECKING:
    from collections.abc import Callable, Mapping

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "release.py"
PREVIOUS = "0.4.32"
NUMBER = "0.4.33"
TAG = f"v{NUMBER}"
MAIN = "refs/heads/main"
BRANCH = f"release/{TAG}"
SUBJECT = f"chore(release): Lem {NUMBER}"
ARCHIVE = f"https://github.com/pySilver/lem/archive/refs/tags/{TAG}.tar.gz"
MANIFESTS = (
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json",
)
MOVED = (
    "tests/unit/store/before.py",
    "tests/unit/store/records/before-rich.json",
    "tests/unit/store/records/before-leaving.json",
    "tests/unit/store/records/before-shape.json",
)
OLD_SHA256 = "b" * 64
OLD_COMMIT = "c" * 40
FORMULA = f"""class Lem < Formula
  desc "Lem"
  url "https://github.com/pySilver/lem/archive/refs/tags/v{PREVIOUS}.tar.gz"
  version "{PREVIOUS}"
  sha256 "{OLD_SHA256}"

  resource "uv" do
    url "https://example.com/uv.tar.gz"
    sha256 "{"d" * 64}"
  end

  def install
    (buildpath/"src/lem/build-commit").write("{OLD_COMMIT}\\n")
  end

  test do
    said = {{}}
    assert_equal "{OLD_COMMIT}", said.fetch("commit")
  end
end
"""
# The stubs, each first on `PATH` or in the checkout's `.venv`; each appends its call to
# `$STUB_CALLS`, and runs in the checkout, where the script starts its commands. The stubs of
# `uv` and of the `.venv`'s python write `$STUB_EDIT_TEXT` into `$STUB_EDIT` when their call is
# `$STUB_EDIT_AT`: the owner's edit made during that step.
STUBS = {
    "uv": """#!/bin/sh
echo "uv $*" >> "$STUB_CALLS"
if [ "uv $*" = "${STUB_EDIT_AT:-}" ]; then printf '%s' "$STUB_EDIT_TEXT" > "$STUB_EDIT"; fi
grep -o '"version": *"[^"]*"' .claude-plugin/plugin.json > .venv/synced
""",
    "lem": """#!/bin/sh
echo "lem $*" >> "$STUB_CALLS"
if [ "$*" = "use" ]; then printf '{"ok":true,"result":{"runs":"%s"}}\\n' "$STUB_RUNS"; fi
""",
    "curl": """#!/bin/sh
echo "curl $*" >> "$STUB_CALLS"
printf 'archive of %s\\n' "$4" > "$3"
""",
}
# The simulated GitHub: its pull requests in `$STUB_GITHUB`, its repository the bare origin
# `$STUB_ORIGIN`, which it changes as GitHub does, with no hook. Each job of `$STUB_JOBS`
# (`NAME=CONCLUSION,...`) is not reported for the first `$STUB_LATE` reads of its check runs
# but the last of them, where it is `in_progress`, then ends as its conclusion says; the job
# `$STUB_MISSING` never runs. Each read also gives a run of the job on an older head, a run of
# another app, and an older run of GitHub Actions, all failed, which the script must skip. The
# first `$STUB_API_FAIL` reads fail. A `main` that `$STUB_PROTECTED` protects is `BLOCKED` until
# the jobs pass, `BEHIND` once it moved, and refuses the merge before; the first read of the
# merge state is always `UNKNOWN`. `$STUB_MOVE` lands a docs commit on `main` at the first `view` of the state
# or just before the `merge`; `$STUB_STOP` sends the script SIGTERM at that first `view`;
# `$STUB_MERGE` is `ok`, `lost` (merged, and the answer lost), `refuse`, `tree` (a squash
# that adds a file), or `astray` (the base changed to `elsewhere`, a branch at `main`, and the
# squash lands there, with `main` left where it was).
GITHUB = r"""
import json, os, signal, subprocess, sys, tempfile
from urllib.parse import parse_qs, urlsplit
from pathlib import Path

args = sys.argv[1:]
with open(os.environ["STUB_CALLS"], "a") as calls:
    calls.write("gh " + " ".join(args).replace("\n", " | ") + "\n")
STATE = Path(os.environ["STUB_GITHUB"])
ORIGIN = os.environ["STUB_ORIGIN"]
pulls = json.loads(STATE.read_text()) if STATE.exists() else []


def git(*words, index="", text=""):
    env = {**os.environ, "GIT_COMMITTER_NAME": "GitHub", "GIT_COMMITTER_EMAIL": "noreply@github.com"}
    if index:
        env["GIT_INDEX_FILE"] = index
    done = subprocess.run(["git", "-C", ORIGIN, *words], input=text, env=env,
                          capture_output=True, text=True, check=True)
    return done.stdout.strip()


def flag(name):
    return args[args.index(name) + 1] if name in args else ""


def with_file(tree, path, text):
    blob = git("hash-object", "-w", "--stdin", text=text)
    with tempfile.TemporaryDirectory() as place:
        index = str(Path(place) / "index")
        git("read-tree", tree, index=index)
        git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", index=index)
        return git("write-tree", index=index)


def moved(at):
    if os.environ.get("STUB_MOVE") != at:
        return
    main = git("rev-parse", "refs/heads/main")
    tree = with_file(main, "work/later.txt", "a later page\n")
    later = git("commit-tree", tree, "-p", main, "-m", "docs: a later page")
    git("update-ref", "refs/heads/main", later, main)


def pull():
    return next(p for p in pulls if str(p["number"]) == args[2])


PROTECTED = bool(os.environ.get("STUB_PROTECTED"))
LATE = int(os.environ.get("STUB_LATE") or 0)
JOBS = dict(pair.split("=") for pair in os.environ["STUB_JOBS"].split(","))
MISSING = os.environ.get("STUB_MISSING", "")


def check_runs(chosen, name):
    reads = chosen.setdefault("reads", {})
    reads[name] = reads.get(name, 0) + 1
    sha = chosen["headRefOid"]
    actions, other = {"slug": "github-actions"}, {"slug": "someone-else"}
    runs = [
        {"id": 1, "name": name, "head_sha": chosen["baseRefOid"], "status": "completed",
         "conclusion": "failure", "app": actions},
        {"id": 2, "name": name, "head_sha": sha, "status": "completed",
         "conclusion": "success" if name == MISSING else "failure", "app": other},
    ]
    if name == MISSING or reads[name] < LATE:
        return runs
    if reads[name] == LATE:
        return [*runs, {"id": 9, "name": name, "head_sha": sha, "status": "in_progress",
                        "conclusion": None, "app": actions}]
    return [*runs,
            {"id": 3, "name": name, "head_sha": sha, "status": "completed",
             "conclusion": "failure", "app": actions},
            {"id": 10 + reads[name], "name": name, "head_sha": sha, "status": "completed",
             "conclusion": JOBS[name], "app": actions}]


def passed(chosen):
    reads = chosen.get("reads", {})
    return all(reads.get(name, 0) > LATE and JOBS[name] == "success" and name != MISSING
               for name in JOBS)


def merge_state(chosen):
    if chosen["views"] == 1:
        return "UNKNOWN"
    if not PROTECTED:
        return "CLEAN"
    if git("rev-parse", "refs/heads/main") != chosen["baseRefOid"]:
        return "BEHIND"
    return "CLEAN" if passed(chosen) else "BLOCKED"


def done(out="", err="", code=0, *, stop=False):
    STATE.write_text(json.dumps(pulls))
    # The script can kill this child as soon as it gets the signal.
    # Its cleanup must find the pull request intact.
    if stop:
        os.kill(os.getppid(), signal.SIGTERM)
    print(out, end="")
    print(err, end="", file=sys.stderr)
    sys.exit(code)


def merge(chosen):
    behaviour = os.environ.get("STUB_MERGE", "ok")
    if behaviour == "refuse" or PROTECTED and not passed(chosen):
        done(err="the base branch policy prohibits the merge\n", code=1)
    moved("merge")
    head = git("rev-parse", "refs/heads/" + chosen["headRefName"])
    if chosen["state"] != "OPEN" or head != flag("--match-head-commit"):
        done(err="Head branch was modified\n", code=1)
    main = git("rev-parse", "refs/heads/main")
    if behaviour == "astray":
        chosen["baseRefName"] = "elsewhere"
        git("update-ref", "refs/heads/elsewhere", main)
    target = "refs/heads/" + chosen["baseRefName"]
    tree = git("merge-tree", "--write-tree", main, head).splitlines()[0]
    if behaviour == "tree":
        tree = with_file(tree, "work/extra.txt", "a file nobody tested\n")
    message = flag("--subject") + ("\n\n" + flag("--body") if flag("--body") else "")
    squashed = git("commit-tree", tree, "-p", main, "-m", message)
    git("update-ref", target, squashed, main)
    if "--delete-branch" in args:
        git("update-ref", "-d", "refs/heads/" + chosen["headRefName"])
    chosen.update(state="MERGED", mergeCommit={"oid": squashed})
    if behaviour == "lost":
        done(err="connection reset by peer\n", code=1)
    done("Squashed and merged\n")


command = " ".join(args[:2])
if command == "repo clone":
    subprocess.run(["git", "clone", "-q", os.environ["STUB_TAP"], args[3]], check=True)
elif command == "pr list":
    wanted = flag("--state") or "open"
    done(json.dumps([p for p in pulls if p["headRefName"] == flag("--head")
                     and wanted in ("all", p["state"].lower())]))
elif command == "pr create":
    head = git("rev-parse", "refs/heads/" + flag("--head"))
    number = len(pulls) + 1
    git("update-ref", f"refs/pull/{number}/head", head)
    pulls.append({"number": number, "state": "OPEN", "headRefName": flag("--head"),
                  "headRefOid": head, "title": flag("--title"), "body": flag("--body"),
                  "mergeCommit": None, "isCrossRepository": False, "views": 0,
                  "baseRefName": flag("--base"),
                  "baseRefOid": git("rev-parse", "refs/heads/main")})
    done(f"https://github.com/pySilver/lem/pull/{number}\n")
elif command[:3] == "api":
    counted = STATE.parent / "api-calls"
    count = int(counted.read_text()) + 1 if counted.exists() else 1
    counted.write_text(str(count))
    if count <= int(os.environ.get("STUB_API_FAIL") or 0):
        done(err="HTTP 502: Bad Gateway\n", code=1)
    split = urlsplit(args[1])
    sha = split.path.split("/")[-2]
    raw = split.query.split("check_name=", 1)[1].split("&", 1)[0]
    if " " in args[1] or "/" in raw:
        done(err="HTTP 400: check_name is not encoded\n", code=1)
    name = parse_qs(split.query)["check_name"][0]
    chosen = next(p for p in pulls if p.get("headRefOid") == sha)
    runs = check_runs(chosen, name)
    done(json.dumps({"total_count": len(runs), "check_runs": runs}))
elif command == "pr merge":
    merge(pull())
elif command == "pr view" and "mergeStateStatus" in flag("--json"):
    chosen = pull()
    chosen["views"] = chosen.get("views", 0) + 1
    if chosen["views"] == 1:
        moved("view")
        if os.environ.get("STUB_STOP"):
            done(stop=True)
    state = merge_state(chosen)
    mergeable = {"UNKNOWN": "UNKNOWN", "DIRTY": "CONFLICTING"}.get(state, "MERGEABLE")
    done(json.dumps({**chosen, "mergeStateStatus": state, "mergeable": mergeable}))
elif command == "pr view":
    done(json.dumps(pull()))
elif command == "pr close":
    pull()["state"] = "CLOSED"
    done("Closed\n")
elif command not in ("release create", "workflow run"):
    done(err="the simulated GitHub has no " + command + "\n", code=2)
"""
PYTHON_STUB = """#!/bin/sh
echo "python $*" >> "$STUB_CALLS"
if [ "python $*" = "${STUB_EDIT_AT:-}" ]; then printf '%s' "$STUB_EDIT_TEXT" > "$STUB_EDIT"; fi
if [ -n "${STUB_RED:-}" ] && [ "$*" = "-I -B tests --level $STUB_RED" ]; then
  echo "stub level $STUB_RED: 1 failed"
  exit 1
fi
case "$3" in
  *move_before.py) printf 'BEFORE = "%s"\\n' "$4" > tests/unit/store/before.py ;;
esac
exit 0
"""
REFUSE = "#!/bin/sh\necho 'refused by the case'\nexit 1\n"
# Origin as a protected `main` and, while `refuse-tags` is there, a tag rule: each push of `main`
# is refused and logged in `refused-main`; only the simulated GitHub, or a case landing a pull
# request as GitHub with `STUB_AS_GITHUB`, moves `main`.
PROTECTED = """#!/bin/sh
while read old new ref; do
  case "$ref" in
    refs/heads/main) if [ -z "${STUB_AS_GITHUB:-}" ]; then
      echo "$ref $new" >> refused-main; echo "main is protected"; exit 1; fi ;;
    refs/tags/*) if [ -e refuse-tags ]; then echo "tags are refused"; exit 1; fi ;;
  esac
done
"""
# The calls of the steps up to the merge that run on the Mac, in their order, with the full run.
BEFORE_MERGE = [
    "python -I -B tests --level full",
    "uv sync --locked",
    f"python -I -B tests/unit/store/move_before.py {PREVIOUS}",
    "python -I -B tests --level release",
]


@dataclass(frozen=True)
class World:
    """The checkout, its origin, the tap, the stubs' calls, the simulated GitHub's pull requests
    and the script's temporary folder."""

    checkout: Path
    seed: Path
    origin: Path
    tap: Path
    calls: Path
    github: Path
    temporary: Path
    stubs: Path


def executable(path: Path, text: str) -> None:
    """A file that runs."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def commit(where: Path, subject: str, files: Mapping[str, bytes]) -> None:
    """A commit of `files`."""
    write(where, dict[str, bytes | None](files))
    run_git(where, "add", "--all")
    run_git(where, "commit", "--quiet", "--allow-empty", "--message", subject)


def manifests(number: str) -> dict[str, bytes]:
    """The three files that carry the version."""
    plugin = f'{{\n  "name": "lem",\n  "version": "{number}"\n}}\n'.encode()
    market = (
        '{\n  "plugins": [\n    {\n      "name": "lem",\n'
        f'      "version": "{number}",\n'
        '      "source": {"url": "https://github.com/pySilver/lem.git", '
        f'"ref": "v{number}"}}\n    }}\n  ]\n}}\n'
    ).encode()
    return {MANIFESTS[0]: plugin, MANIFESTS[1]: market, MANIFESTS[2]: plugin}


def made(folder: Path, subjects: tuple[str, ...]) -> World:
    """The release `v0.4.32` with `subjects` committed after it, its protected bare origin and
    its clone, the bare tap, the stubs, the simulated GitHub and an untracked `amp`."""
    seed, origin, checkout = folder / "seed", folder / "origin.git", folder / "checkout"
    seed.mkdir()
    run_git(seed, "init", "--quiet", "--initial-branch", "main")
    files = {
        **manifests(PREVIOUS),
        "README.md": b"Lem\n",
        "scripts/release.py": SCRIPT.read_bytes(),
        MOVED[0]: b'BEFORE = "0.4.31"\n',
        **dict.fromkeys(MOVED[1:], b"{}\n"),
    }
    commit(seed, f"chore(release): Lem {PREVIOUS}", files)
    run_git(seed, "tag", f"v{PREVIOUS}")
    for number, subject in enumerate(subjects):
        commit(seed, subject, {f"work/{number}.txt": subject.encode()})
    run_git(folder, "clone", "--quiet", "--bare", str(seed), str(origin))
    executable(origin / "hooks/pre-receive", PROTECTED)
    run_git(folder, "clone", "--quiet", str(origin), str(checkout))
    tap_seed, tap = folder / "tap-seed", folder / "tap.git"
    tap_seed.mkdir()
    run_git(tap_seed, "init", "--quiet", "--initial-branch", "main")
    commit(tap_seed, f"lem {PREVIOUS}", {"Formula/lem.rb": FORMULA.encode()})
    run_git(folder, "clone", "--quiet", "--bare", str(tap_seed), str(tap))
    stubs = folder / "stubs"
    for name, text in STUBS.items():
        executable(stubs / name, text)
    executable(stubs / "gh", f"#!{sys.executable} -I\n{GITHUB}")
    executable(checkout / ".venv/bin/python", PYTHON_STUB)
    (checkout / "amp").write_bytes(b"the owner's own file\n")
    temporary = folder / "tmp"
    temporary.mkdir()
    return World(
        checkout,
        seed,
        origin,
        tap,
        folder / "calls",
        folder / "github.json",
        temporary,
        stubs,
    )


@dataclass(frozen=True)
class Edit:
    """The owner's edit of a tracked file, made while the stub of the call `at` runs."""

    at: str = ""
    path: str = ""
    text: bytes = b""


NO_EDIT = Edit()


@dataclass(frozen=True)
class GitHub:
    """What the simulated GitHub does: whether `main` is protected, how many reads of its check
    runs each job comes after and how it ends, a job that never runs, how many reads fail,
    when a docs commit lands on `main`, how its merge goes, whether it stops the script, and
    the script's `--checks-limit`."""

    protected: bool = False
    late: int = 0
    portable: str = "success"
    full: str = "success"
    missing: str = ""
    api_fail: int = 0
    move: str = ""
    merge: str = "ok"
    stop: bool = False
    limit: str = ""


AS_TODAY = GitHub()


def released(
    world: World,
    *args: str,
    red: str = "",
    runs: str = "main",
    edit: Edit = NO_EDIT,
    github: GitHub = AS_TODAY,
) -> subprocess.CompletedProcess[str]:
    """The script as the owner runs it, from the checkout's root."""
    env = {
        **git_env(),
        "PATH": f"{world.stubs}{os.pathsep}{os.environ['PATH']}",
        "TMPDIR": str(world.temporary),
        "STUB_CALLS": str(world.calls),
        "STUB_TAP": str(world.tap),
        "STUB_ORIGIN": str(world.origin),
        "STUB_GITHUB": str(world.github),
        "STUB_PROTECTED": "1" if github.protected else "",
        "STUB_LATE": str(github.late),
        "STUB_STOP": "1" if github.stop else "",
        "STUB_JOBS": f"Lem / portable={github.portable},Lem / full={github.full}",
        "STUB_MISSING": github.missing,
        "STUB_API_FAIL": str(github.api_fail),
        "STUB_MOVE": github.move,
        "STUB_MERGE": github.merge,
        "STUB_RED": red,
        "STUB_RUNS": runs,
        "STUB_EDIT_AT": edit.at,
        "STUB_EDIT": edit.path,
        "STUB_EDIT_TEXT": edit.text.decode(),
    }
    return subprocess.run(
        [
            *(sys.executable, "-I", "-B", "scripts/release.py", "--every", "0"),
            *(("--checks-limit", github.limit) if github.limit else ()),
            *args,
        ],
        cwd=world.checkout,
        capture_output=True,
        text=True,
        env=env,
        check=False,
        timeout=300,
    )


def calls(world: World) -> list[str]:
    """The stubs' calls, in their order."""
    if not world.calls.exists():
        return []
    return world.calls.read_text().splitlines()


def on_the_mac(world: World) -> list[str]:
    """The calls of the steps that run on the Mac: the stubs of `python` and `uv`."""
    return [call for call in calls(world) if call.startswith(("python", "uv"))]


def pulls(world: World) -> list[dict[str, Any]]:
    """The simulated GitHub's pull requests."""
    return json.loads(world.github.read_text()) if world.github.exists() else []


def refs(repo: Path) -> dict[str, str]:
    """Each branch and tag of `repo`, with its commit."""
    listed = run_git(repo, "for-each-ref", "--format=%(refname) %(objectname)")
    return dict(line.split(" ") for line in listed.splitlines() if " " in line)


def tracked(world: World) -> dict[str, bytes]:
    """The bytes of each file the script may write, and of `amp`."""
    names = (*MANIFESTS, *MOVED, "amp")
    return {name: (world.checkout / name).read_bytes() for name in names}


def kept(world: World) -> tuple[object, ...]:
    """What a run that changes nothing leaves as it found: the branch, HEAD, the tags, the
    files, the changes git sees, origin's refs and the pull requests."""
    return (
        run_git(world.checkout, "symbolic-ref", "-q", "HEAD"),
        run_git(world.checkout, "rev-parse", "HEAD"),
        run_git(world.checkout, "tag", "--list"),
        tracked(world),
        run_git(world.checkout, "status", "--porcelain"),
        refs(world.origin),
        pulls(world),
    )


def synced(world: World) -> str:
    """The version the last `uv sync` installed into the checkout's `.venv`."""
    return (world.checkout / ".venv/synced").read_text()


def no_push_of_main(world: World) -> bool:
    """Whether origin refused no push of `main`: the script never tried one."""
    return not (world.origin / "refused-main").exists()


def landed(
    world: World,
    subject: str,
    files: Mapping[str, bytes],
    *also: str,
    onto: str = "main",
) -> str:
    """A commit on origin's ONTO that origin takes as GitHub's own, as the merge of a pull
    request, made in a clone of its own from `main` and pushed to ONTO and to each ref of
    ALSO."""
    clone = world.seed.parent / f"clone-{len(list(world.seed.parent.iterdir()))}"
    run_git(world.seed.parent, "clone", "--quiet", str(world.origin), str(clone))
    commit(clone, subject, files)
    subprocess.run(
        ["git", "-C", str(clone), "push", "--quiet", "origin", f"HEAD:{onto}"]
        + [f"HEAD:{ref}" for ref in also],
        env={**git_env(), "STUB_AS_GITHUB": "1"},
        check=True,
        capture_output=True,
    )
    return run_git(clone, "rev-parse", "HEAD")


def on_origins_main(world: World) -> None:
    """The checkout on origin's `main`, as the owner puts it: `git switch main` and a
    fast-forward."""
    run_git(world.checkout, "switch", "--quiet", "main")
    run_git(world.checkout, "pull", "--quiet", "--ff-only", "origin", "main")


SUBJECTS = ("feat(board): a column", "fix(land): a wait", "docs: a page")


def published(world: World) -> list[list[str]]:
    """The calls to GitHub, `lem` and `curl`, each as its first three words, without the
    reads of the pull request's state and checks while the script waits."""
    return [
        call.split(" ", 3)[:3]
        for call in calls(world)
        if call.startswith(("gh", "lem", "curl"))
        and not call.startswith(("gh pr view", "gh api"))
    ]


def nothing_before(_world: World) -> str:
    """No leftover of an earlier run, and no fork."""
    return ""


def on_a_branch(world: World, subject: str, files: Mapping[str, bytes]) -> str:
    """A commit on the checkout's `HEAD`, pushed from a clone of its own as `release/v0.4.33`
    alone; its commit."""
    clone = world.seed.parent / "branch-clone"
    run_git(world.seed.parent, "clone", "--quiet", str(world.origin), str(clone))
    commit(clone, subject, files)
    run_git(clone, "push", "--quiet", "origin", f"HEAD:refs/heads/{BRANCH}")
    return run_git(clone, "rev-parse", "HEAD")


def stale_branch(world: World) -> str:
    """A `release/v0.4.33` that an earlier run pushed before it was stopped, with no pull
    request: the release commit of the script, the manifests at the version."""
    on_a_branch(world, SUBJECT, manifests(NUMBER))
    return f"deleted {BRANCH} at "


def foreign_branch(world: World) -> str:
    """A `release/v0.4.33` on origin that somebody else made, with no pull request."""
    on_a_branch(world, "wip: my own release notes", {"work/notes.txt": b"mine\n"})
    return BRANCH


def api_fails_twice(_world: World) -> str:
    """Nothing before; the simulated GitHub fails the first two reads of the check runs."""
    return ""


def fork_pull(world: World) -> str:
    """An open pull request from a fork whose branch has the same name."""
    head = run_git(world.checkout, "rev-parse", "HEAD")
    fork = {"number": 1, "state": "OPEN", "headRefName": BRANCH, "headRefOid": head}
    world.github.write_text(
        json.dumps(
            [{**fork, "body": "", "mergeCommit": None, "isCrossRepository": True}]
        )
    )
    return ""


@pytest.mark.parametrize(
    ("runs", "green", "github", "before"),
    [
        pytest.param(
            "main",
            False,
            AS_TODAY,
            nothing_before,
            id="a Mac that runs main, main requires no check",
        ),
        pytest.param(
            "release",
            True,
            GitHub(protected=True, late=2),
            nothing_before,
            id="the night's job, a protected main whose check comes late and passes",
        ),
        pytest.param(
            "main",
            False,
            GitHub(merge="lost"),
            nothing_before,
            id="the answer of the merge is lost",
        ),
        pytest.param(
            "main",
            False,
            AS_TODAY,
            stale_branch,
            id="a release branch that an earlier run left with no pull request",
        ),
        pytest.param(
            "main",
            False,
            AS_TODAY,
            fork_pull,
            id="a fork's open pull request with the same branch name",
        ),
        pytest.param(
            "main",
            False,
            GitHub(api_fail=2),
            api_fails_twice,
            id="the first two reads of the check runs fail",
        ),
    ],
)
def test_a_release_goes_through_a_version_pull_request_and_tags_its_merge(
    tmp_path: Path,
    runs: str,
    *,
    green: bool,
    github: GitHub,
    before: Callable[[World], str],
) -> None:
    world = made(tmp_path, SUBJECTS)
    said = before(world)
    start = run_git(world.checkout, "rev-parse", "HEAD")
    args = ("--full-run-green", start[:8]) if green else ()
    ran = released(world, *args, runs=runs, github=github)
    assert ran.returncode == 0, ran.stdout
    assert any(line.startswith(said) for line in ran.stdout.splitlines()), ran.stdout
    assert on_the_mac(world) == BEFORE_MERGE[1 if green else 0 :]
    [pull] = [pull for pull in pulls(world) if not pull["isCrossRepository"]]
    forks = [pull["state"] for pull in pulls(world) if pull["isCrossRepository"]]
    assert forks == (["OPEN"] if before is fork_pull else [])
    asked = [call for call in calls(world) if call.startswith("gh api")]
    assert {call.split("/")[4] for call in asked} == {pull["headRefOid"]}
    assert len(asked) >= 2 * (github.late + 1) + github.api_fail
    assert (pull["state"], pull["headRefName"], pull["title"]) == (
        "MERGED",
        BRANCH,
        SUBJECT,
    )
    assert f"tested-base: {start}" in str(pull["body"]).splitlines()
    origin = refs(world.origin)
    merge = origin[MAIN]
    assert pull["mergeCommit"] == {"oid": merge}
    assert merge != pull["headRefOid"]
    assert origin[f"refs/tags/{TAG}"] == merge
    assert run_git(world.origin, "log", "-1", "--format=%s %P", merge) == (
        f"{SUBJECT} {start}"
    )
    assert f"refs/heads/{BRANCH}" not in origin
    assert no_push_of_main(world)
    for name in MANIFESTS:
        text = run_git(world.origin, "show", f"{TAG}:{name}")
        assert f'"version": "{NUMBER}"' in text, name
    assert f'"ref": "{TAG}"' in run_git(world.origin, "show", f"{TAG}:{MANIFESTS[1]}")
    assert run_git(world.origin, "show", f"{TAG}:{MOVED[0]}") == (
        f'BEFORE = "{PREVIOUS}"'
    )
    assert run_git(world.checkout, "symbolic-ref", "-q", "HEAD") == MAIN
    assert run_git(world.checkout, "rev-parse", "HEAD") == merge
    lem_use = (
        [["lem", "use"], ["lem", "use", "main"]] if runs == "main" else [["lem", "use"]]
    )
    assert published(world) == [
        ["gh", "pr", "list"],
        ["gh", "pr", "create"],
        ["gh", "pr", "merge"],
        *lem_use,
        ["gh", "repo", "clone"],
        ["curl", "-fsSL", "-o"],
        ["gh", "release", "create"],
        ["gh", "workflow", "run"],
    ]
    outside = [
        call for call in calls(world) if call.startswith(("gh r", "gh w", "curl"))
    ]
    assert "pySilver/homebrew-tap" in outside[0].split()
    assert outside[1].split()[-1] == ARCHIVE
    assert outside[2].split()[3] == TAG
    assert f"--title Lem {NUMBER}" in outside[2]
    site = outside[3].split()
    assert (site[3], site[site.index("--ref") + 1]) == ("pages.yml", "main")
    sha256 = hashlib.sha256(f"archive of {ARCHIVE}\n".encode()).hexdigest()
    formula = run_git(world.tap, "show", "main:Formula/lem.rb")
    assert f'  url "{ARCHIVE}"' in formula
    assert f'  version "{NUMBER}"' in formula
    assert f'  sha256 "{sha256}"' in formula
    assert f'build-commit").write("{merge}\\n")' in formula
    assert f'assert_equal "{merge}", said.fetch("commit")' in formula
    assert run_git(world.tap, "log", "-1", "--format=%s", "main") == f"lem {NUMBER}"
    assert ran.stdout.strip().splitlines()[-1].startswith(f"Lem {NUMBER} is released")


@pytest.mark.parametrize(
    ("red", "github", "red_at", "opened"),
    [
        pytest.param(
            "release",
            AS_TODAY,
            "the release level",
            False,
            id="a red release level",
        ),
        pytest.param(
            "",
            GitHub(protected=True, late=1, full="failure"),
            "the checks",
            True,
            id="the job Lem / full fails on a protected main",
        ),
        pytest.param(
            "",
            GitHub(portable="skipped"),
            "the checks",
            True,
            id="the job Lem / portable is skipped",
        ),
        pytest.param(
            "",
            GitHub(missing="Lem / full", limit="0"),
            "the checks",
            True,
            id="only another app's job Lem / full passes, and the limit comes",
        ),
        pytest.param(
            "",
            GitHub(api_fail=99, limit="0"),
            "the checks",
            True,
            id="each read of the check runs fails until the limit",
        ),
        pytest.param(
            "",
            GitHub(move="view"),
            "main moved during the release",
            True,
            id="a docs pull request lands on main during the checks",
        ),
        pytest.param(
            "",
            GitHub(protected=True, move="view"),
            "main moved during the release",
            True,
            id="a docs pull request lands on a protected main during the checks",
        ),
        pytest.param(
            "",
            GitHub(stop=True),
            "stopped by SIGTERM",
            True,
            id="a stop signal while the script waits for the checks",
        ),
        pytest.param(
            "",
            GitHub(merge="refuse"),
            "the merge",
            True,
            id="GitHub refuses the merge",
        ),
    ],
)
def test_a_red_before_the_merge_puts_back_only_what_the_script_made(
    tmp_path: Path, red: str, github: GitHub, red_at: str, *, opened: bool
) -> None:
    world = made(tmp_path, SUBJECTS)
    start = run_git(world.checkout, "rev-parse", "HEAD")
    files = tracked(world)
    ran = released(world, red=red, github=github)
    assert ran.returncode == 1, ran.stdout
    assert f"red at: {red_at}" in ran.stdout.splitlines()
    assert [call for call in calls(world) if call.startswith(("lem", "curl"))] == []
    assert [pull["state"] for pull in pulls(world)] == (["CLOSED"] if opened else [])
    assert run_git(world.checkout, "symbolic-ref", "-q", "HEAD") == MAIN
    assert run_git(world.checkout, "rev-parse", "HEAD") == start
    assert run_git(world.checkout, "tag", "--list") == f"v{PREVIOUS}"
    assert tracked(world) == files
    assert run_git(world.checkout, "status", "--porcelain") == "?? .venv/\n?? amp"
    assert f'"{PREVIOUS}"' in synced(world)
    origin = refs(world.origin)
    assert f"refs/tags/{TAG}" not in origin
    assert f"refs/heads/{BRANCH}" not in origin
    assert run_git(world.origin, "log", "-1", "--format=%s", "main") != SUBJECT
    assert (origin[MAIN] == start) == (not github.move)
    assert no_push_of_main(world)
    assert list(world.temporary.iterdir()) == []


OWNERS_PLUGIN = manifests(PREVIOUS)[MANIFESTS[0]].replace(
    b'"name": "lem",', b'"name": "lem",\n  "description": "the owner\'s edit",'
)


@pytest.mark.parametrize(
    ("edit", "red_at", "steps"),
    [
        pytest.param(
            Edit(BEFORE_MERGE[0], MANIFESTS[0], OWNERS_PLUGIN),
            "the version",
            1,
            id="plugin.json edited during the full run",
        ),
        pytest.param(
            Edit(BEFORE_MERGE[0], MOVED[1], b'{"edited": true}\n'),
            "the version",
            1,
            id="a record edited during the full run",
        ),
        pytest.param(
            Edit(BEFORE_MERGE[1], MOVED[0], b'BEFORE = "edited"\n'),
            "move_before",
            2,
            id="before.py edited during uv sync",
        ),
    ],
)
def test_an_edit_nobody_committed_during_the_run_stops_it_and_goes_into_no_release(
    tmp_path: Path, edit: Edit, red_at: str, steps: int
) -> None:
    world = made(tmp_path, SUBJECTS)
    start = run_git(world.checkout, "rev-parse", "HEAD")
    files = tracked(world)
    origin = refs(world.origin)
    ran = released(world, edit=edit)
    assert ran.returncode == 1, ran.stdout
    assert f"red at: {red_at}" in ran.stdout
    assert any(edit.path in line for line in ran.stdout.splitlines()), ran.stdout
    assert on_the_mac(world)[:steps] == BEFORE_MERGE[:steps]
    assert BEFORE_MERGE[2] not in calls(world)
    assert run_git(world.checkout, "rev-parse", "HEAD") == start
    assert run_git(world.checkout, "tag", "--list") == f"v{PREVIOUS}"
    assert refs(world.origin) == origin
    assert pulls(world) == []
    assert tracked(world) == {**files, edit.path: edit.text}
    assert run_git(world.checkout, "status", "--porcelain") == (
        f" M {edit.path}\n?? .venv/\n?? amp"
    )
    if steps > 1:
        assert f'"{PREVIOUS}"' in synced(world)
    assert list(world.temporary.iterdir()) == []


@pytest.mark.parametrize(
    ("subjects", "code", "said", "steps"),
    [
        pytest.param(
            (),
            0,
            f"no release: no new commit since v{PREVIOUS}",
            [],
            id="no commit since the tag",
        ),
        pytest.param(
            (f"chore(release): Lem {NUMBER}",),
            0,
            f"no release: no new commit since v{PREVIOUS}",
            [],
            id="only a release commit since the tag",
        ),
        pytest.param(
            ("docs: a page",),
            1,
            f"Lem {NUMBER}: the release after v{PREVIOUS}",
            BEFORE_MERGE[:1],
            id="a docs commit since the tag counts",
        ),
    ],
)
def test_with_no_new_commit_since_the_last_tag_the_script_makes_no_release(
    tmp_path: Path, subjects: tuple[str, ...], code: int, said: str, steps: list[str]
) -> None:
    world = made(tmp_path, subjects)
    before = kept(world)
    # A release that starts stops at a red full run, which changes nothing.
    ran = released(world, red="full")
    assert ran.returncode == code, ran.stdout
    assert said in ran.stdout.splitlines()
    assert on_the_mac(world) == steps
    assert kept(world) == before


def on_feature(world: World) -> str:
    """The checkout on a branch of its own."""
    run_git(world.checkout, "switch", "--quiet", "-c", "feature")
    return "feature"


def edited(world: World) -> str:
    """`README.md` edited and not committed."""
    (world.checkout / "README.md").write_text("Lem, edited\n")
    return "README.md"


def staged(world: World) -> str:
    """`README.md` edited and staged."""
    edited(world)
    run_git(world.checkout, "add", "README.md")
    return "README.md"


def behind(world: World) -> str:
    """Origin's `main` moved after the checkout's last fetch."""
    landed(world, "feat(board): another column", {"work/later.txt": b"later\n"})
    return "origin/main"


def ahead(world: World) -> str:
    """A commit on the checkout's `main` that origin does not hold."""
    commit(world.checkout, "fix(land): a local fix", {"work/local.txt": b"local\n"})
    return "origin/main"


def open_pull(world: World) -> str:
    """A version pull request that an earlier run left open."""
    head = run_git(world.checkout, "rev-parse", "HEAD")
    opened = {"number": 7, "state": "OPEN", "headRefName": BRANCH, "headRefOid": head}
    world.github.write_text(
        json.dumps(
            [{**opened, "body": "", "mergeCommit": None, "isCrossRepository": False}]
        )
    )
    return "#7"


def untracked(_world: World) -> str:
    """Only the untracked `amp`, which every checkout of these cases holds."""
    return ""


@pytest.mark.parametrize(
    "unfit",
    [
        pytest.param(on_feature, id="not on main"),
        pytest.param(edited, id="an edit"),
        pytest.param(staged, id="a staged edit"),
        pytest.param(behind, id="behind origin"),
        pytest.param(ahead, id="ahead of origin"),
        pytest.param(open_pull, id="a version pull request still open"),
        pytest.param(foreign_branch, id="a release branch that is not the script's"),
        pytest.param(untracked, id="an untracked file only"),
    ],
)
def test_the_script_refuses_a_checkout_that_is_not_main_clean_at_origin_and_changes_nothing(
    tmp_path: Path, unfit: Callable[[World], str]
) -> None:
    world = made(tmp_path, SUBJECTS)
    named = unfit(world)
    before = kept(world)
    # A start that is not refused stops at a red full run, which changes nothing.
    ran = released(world, red="full")
    assert ran.returncode == 1, ran.stdout
    lines = ran.stdout.splitlines()
    refused = [line for line in lines if line.startswith("refused: ")]
    assert [named in line for line in refused] == ([True] if named else []), ran.stdout
    assert any(line.startswith("fix: ") for line in lines) == bool(named)
    assert on_the_mac(world) == ([] if named else BEFORE_MERGE[:1])
    assert kept(world) == before


def another_commit(world: World) -> tuple[str, ...]:
    """`--full-run-green` of the commit before `HEAD`."""
    other = run_git(world.checkout, "rev-parse", "--short=8", "HEAD~1")
    return ("--full-run-green", other)


@pytest.mark.parametrize(
    ("given", "code", "said"),
    [
        pytest.param(
            another_commit,
            1,
            "is not HEAD",
            id="--full-run-green of another commit than HEAD",
        ),
        pytest.param(
            lambda _world: ("--every", "-1"),
            2,
            "argument --every",
            id="--every -1",
        ),
        pytest.param(
            lambda _world: ("--every", "nan"),
            2,
            "argument --every",
            id="--every nan",
        ),
        pytest.param(
            lambda _world: ("--checks-limit", "inf"),
            2,
            "argument --checks-limit",
            id="--checks-limit inf",
        ),
    ],
)
def test_an_option_the_script_cannot_use_is_refused_and_changes_nothing(
    tmp_path: Path, given: Callable[[World], tuple[str, ...]], code: int, said: str
) -> None:
    world = made(tmp_path, SUBJECTS)
    args = given(world)
    before = kept(world)
    refused = released(world, *args)
    assert refused.returncode == code, refused.stdout
    assert said in refused.stdout + refused.stderr
    assert calls(world) == []
    assert kept(world) == before


@pytest.mark.parametrize(
    ("github", "red_at", "differs", "tagged"),
    [
        pytest.param(
            AS_TODAY,
            "the tap's formula",
            "",
            True,
            id="the tap refuses the push",
        ),
        pytest.param(
            GitHub(move="merge"),
            "the proof",
            "its first parent",
            False,
            id="a docs commit lands just before the squash",
        ),
        pytest.param(
            GitHub(merge="tree"),
            "the proof",
            "its tree",
            False,
            id="the squash holds a file nobody tested",
        ),
        pytest.param(
            GitHub(merge="astray"),
            "the proof",
            "its base is elsewhere, not main",
            False,
            id="the pull request's base changed and the squash lands off main",
        ),
    ],
)
def test_a_red_after_the_merge_undoes_nothing_and_names_what_is_owed(
    tmp_path: Path, github: GitHub, red_at: str, differs: str, *, tagged: bool
) -> None:
    world = made(tmp_path, SUBJECTS)
    executable(world.tap / "hooks/pre-receive", REFUSE)
    tap_main = refs(world.tap)[MAIN]
    ran = released(world, github=github)
    assert ran.returncode == 1, ran.stdout
    lines = ran.stdout.splitlines()
    assert f"Lem {NUMBER} is merged in #1; red at: {red_at}" in lines, ran.stdout
    assert not [line for line in lines if line.startswith(("put back", "#1 closed"))]
    [pull] = pulls(world)
    merge = pull["mergeCommit"]["oid"]
    assert pull["state"] == "MERGED"
    assert no_push_of_main(world)
    assert refs(world.tap)[MAIN] == tap_main
    owed = lines[lines.index(f"Lem {NUMBER} is merged in #1; red at: {red_at}") :]
    if tagged:
        assert refs(world.origin)[f"refs/tags/{TAG}"] == merge
        assert run_git(world.checkout, "rev-parse", "HEAD") == merge
        assert [call for call in calls(world) if call.startswith("gh release")] == []
        assert any(f"gh release create {TAG}" in line for line in owed)
        assert any("gh workflow run pages.yml" in line for line in owed)
        assert any(TAG in line and line.endswith(PREVIOUS) for line in owed)
    else:
        assert f"refs/tags/{TAG}" not in refs(world.origin)
        assert any(line.strip().startswith(differs) for line in owed), ran.stdout
        assert any("nothing is tagged" in line for line in owed)
        assert [call for call in calls(world) if call.startswith("lem")] == []
    assert [
        place.name
        for place in world.temporary.iterdir()
        if place.is_dir() and place.name.startswith(f"lem-release-{TAG}-")
    ] == []


def merged_with_no_tag(world: World) -> str:
    """A release whose tag origin refused after the merge, then a docs pull request merged
    after it, and the checkout put on origin's `main`; the merge commit."""
    (world.origin / "refuse-tags").touch()
    first = released(world)
    assert first.returncode == 1, first.stdout
    assert any("run the script again" in line for line in first.stdout.splitlines())
    (world.origin / "refuse-tags").unlink()
    merge = refs(world.origin)[MAIN]
    landed(world, "docs: a page after the release", {"work/after.txt": b"after\n"})
    on_origins_main(world)
    world.calls.unlink()
    return merge


def merged_by_hand(
    world: World, files: Mapping[str, bytes], *, onto: str = "main"
) -> str:
    """A merged pull request for the version, with the right base and tree, whose commit
    changes FILES and lands on ONTO; the merge commit."""
    start = run_git(world.checkout, "rev-parse", "HEAD")
    merge = landed(world, SUBJECT, files, "refs/pull/1/head", onto=onto)
    merged = {
        "number": 1,
        "state": "MERGED",
        "headRefName": BRANCH,
        "headRefOid": merge,
        "baseRefOid": start,
        "isCrossRepository": False,
    }
    body = f"The release.\n\ntested-base: {start}\n"
    world.github.write_text(
        json.dumps([{**merged, "body": body, "mergeCommit": {"oid": merge}}])
    )
    on_origins_main(world)
    return merge


def merged_unversioned(world: World) -> str:
    """A merge whose commit leaves each manifest at the release before."""
    return merged_by_hand(world, {MOVED[0]: b'BEFORE = "0.4.32"\n'})


def merged_as_released(world: World) -> str:
    """A merge that passes the proof: the release's subject, base, tree and files."""
    return merged_by_hand(world, manifests(NUMBER))


def merged_off_main(world: World) -> str:
    """A merge that passes each other check, on a branch `elsewhere`, with `main` left at the
    tested base and no base named by gh."""
    return merged_by_hand(world, manifests(NUMBER), onto="refs/heads/elsewhere")


def merged_from_a_hand_made_head(world: World) -> str:
    """A merge that passes each other check, whose pull request's head has the merge's tree
    but the commit before the tested base as its parent."""
    merge = merged_as_released(world)
    start = run_git(world.checkout, "rev-parse", f"{merge}^1")
    head = run_git(
        world.checkout,
        *("commit-tree", f"{merge}^{{tree}}", "-p", f"{start}^1", "-m", SUBJECT),
    )
    run_git(
        world.checkout,
        "push",
        "--quiet",
        "--force",
        "origin",
        f"{head}:refs/pull/1/head",
    )
    [record] = pulls(world)
    world.github.write_text(json.dumps([{**record, "headRefOid": head}]))
    return merge


def merged_beyond_the_release(world: World) -> str:
    """A merge whose commit says the version and also changes `README.md`."""
    return merged_by_hand(world, {**manifests(NUMBER), "README.md": b"Lem, released\n"})


@pytest.mark.parametrize(
    ("taken_up", "github", "code", "said"),
    [
        pytest.param(
            merged_with_no_tag,
            AS_TODAY,
            0,
            f"Lem {NUMBER} is released",
            id="a docs pull request merged after the release",
        ),
        pytest.param(
            merged_unversioned,
            AS_TODAY,
            1,
            f"{MANIFESTS[0]} does not say {NUMBER} in each field",
            id="the merge's manifests do not say the version",
        ),
        pytest.param(
            merged_beyond_the_release,
            AS_TODAY,
            1,
            "its changes reach README.md",
            id="the merge changes a file that a release does not write",
        ),
        pytest.param(
            merged_as_released,
            GitHub(full="failure"),
            1,
            "Lem / full: red: failure",
            id="a person merged it, and the job full failed on its head",
        ),
        pytest.param(
            merged_as_released,
            GitHub(missing="Lem / full"),
            1,
            "run the script again after the checks of #1 pass",
            id="a person merged it before the job full ran",
        ),
        pytest.param(
            merged_off_main,
            AS_TODAY,
            1,
            "does not hold it",
            id="the merge is on another branch, not on main",
        ),
        pytest.param(
            merged_from_a_hand_made_head,
            AS_TODAY,
            1,
            "the parent of that head is ",
            id="the head has the tree but not the tested base as its parent",
        ),
    ],
)
def test_the_next_run_takes_up_a_merged_release_with_no_tag_and_opens_no_second_pull_request(
    tmp_path: Path,
    taken_up: Callable[[World], str],
    github: GitHub,
    code: int,
    said: str,
) -> None:
    world = made(tmp_path, SUBJECTS)
    merge = taken_up(world)
    main = refs(world.origin)[MAIN]
    ran = released(world, github=github)
    assert ran.returncode == code, ran.stdout
    assert any(said in line for line in ran.stdout.splitlines()), ran.stdout
    assert [call for call in calls(world) if call.startswith("gh pr create")] == []
    assert on_the_mac(world) == []
    assert refs(world.origin)[MAIN] == main
    assert no_push_of_main(world)
    if code:
        assert f"refs/tags/{TAG}" not in refs(world.origin)
        assert [pull["state"] for pull in pulls(world)] == ["MERGED"]
        return
    assert refs(world.origin)[f"refs/tags/{TAG}"] == merge != main
    formula = run_git(world.tap, "show", "main:Formula/lem.rb")
    assert f'build-commit").write("{merge}\\n")' in formula
    assert [
        call.split(" ", 3)[:3] for call in calls(world) if call.startswith("gh")
    ] == [
        ["gh", "pr", "list"],
        [
            "gh",
            "api",
            f"repos/pySilver/lem/commits/{pulls(world)[0]['headRefOid']}/check-runs?check_name=Lem%20%2F%20portable&filter=latest&per_page=100",
        ],
        [
            "gh",
            "api",
            f"repos/pySilver/lem/commits/{pulls(world)[0]['headRefOid']}/check-runs?check_name=Lem%20%2F%20full&filter=latest&per_page=100",
        ],
        ["gh", "repo", "clone"],
        ["gh", "release", "create"],
        ["gh", "workflow", "run"],
    ]
