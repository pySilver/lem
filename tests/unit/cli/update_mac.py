"""A stand-in Mac for the cases of `lem update` (`test_update.py`): a Claude Code profile with its
lists, a Homebrew keg of Lem, and stand-in `brew`, `claude` and `codex` on a search path of their
own, each in the case's folder.

A stand-in command writes one line for each call into `calls.jsonl` (its words, its folder and the
two variables the update sets or takes out) and answers as `answers.json` beside it says for its
words: an exit, what it prints, and the files it writes, which is how a stand-in `claude plugin
update` moves an install. No real `brew`, `claude` or `codex` runs, and no case asks GitHub.
"""

import json
import sys
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from lem.model.update.facts import App, Claude, Codex, Mac
from lem.model.update.news import Release

if TYPE_CHECKING:
    from pathlib import Path

    from lem.model.update.steps import Step

TARGET = "0.4.33"
OLD = "0.4.32"
RELEASES = (
    Release(tag=f"v{TARGET}", title=f"Lem {TARGET}", body="- feat: the notice"),
    Release(tag=f"v{OLD}", title=f"Lem {OLD}", body="- fix: the look"),
)
FAKE = """#!{python} -I
import json, os, pathlib, sys
here = pathlib.Path(__file__).resolve().parent
words = " ".join([pathlib.Path(sys.argv[0]).name, *sys.argv[1:]])
call = {{
    "line": words,
    "cwd": os.getcwd(),
    "cleanup": os.environ.get("HOMEBREW_NO_INSTALL_CLEANUP"),
    "claudecode": os.environ.get("CLAUDECODE"),
}}
with (here / "calls.jsonl").open("a") as calls:
    calls.write(json.dumps(call) + "\\n")
answers = json.loads((here / "answers.json").read_text())
answer = answers.get(os.getcwd() + " " + words) or answers.get(words) or {{}}
for path, body in answer.get("writes", {{}}).items():
    pathlib.Path(path).write_text(body)
sys.stdout.write(answer.get("print", ""))
sys.exit(answer.get("exit", 0))
"""


@dataclass
class Stand:
    """The stand-in Mac in the folder `root`: the user's home, Claude Code's profile, the
    search path of the stand-in commands of `programs`, and what each of them answers. With no
    `codex` among them, this Mac has no Lem in Codex."""

    root: Path
    programs: tuple[str, ...] = ("brew", "claude")
    answers: dict[str, dict[str, object]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for folder in (self.home, self.profile / "plugins", self.bin, self.lem):
            folder.mkdir(parents=True, exist_ok=True)
        for name in self.programs:
            fake = self.bin / name
            fake.write_text(FAKE.format(python=sys.executable), encoding="utf-8")
            fake.chmod(0o755)
        self.said()

    @property
    def home(self) -> Path:
        """The user's home folder."""
        return self.root / "home"

    @property
    def profile(self) -> Path:
        """Claude Code's folder, as `CLAUDE_CONFIG_DIR` names it."""
        return self.root / "claude"

    @property
    def bin(self) -> Path:
        """The folder of the stand-in commands, the whole search path."""
        return self.root / "bin"

    @property
    def lem(self) -> Path:
        """Lem's home folder."""
        return self.root / "lem"

    @property
    def environ(self) -> dict[str, str]:
        """The environment of the update: the stand-ins alone on the search path, and a
        `CLAUDECODE` that each `claude` step must not get."""
        return {
            "PATH": str(self.bin),
            "HOME": str(self.home),
            "CLAUDE_CONFIG_DIR": str(self.profile),
            "CLAUDECODE": "1",
        }

    def answer(self, line: str, **answer: object) -> None:
        """What the stand-in answers to the words `line`, in any folder, or in the one
        `cd FOLDER && WORDS` names."""
        folder, _, words = line.rpartition(" && ")
        key = f"{folder.removeprefix('cd ')} {words}" if folder else words
        self.answers[key] = answer
        self.said()

    def said(self) -> None:
        """Write the stand-ins' answers beside them."""
        (self.bin / "answers.json").write_text(json.dumps(self.answers), "utf-8")

    def calls(self) -> list[dict[str, str | None]]:
        """Each call of a stand-in, in its order."""
        path = self.bin / "calls.jsonl"
        if not path.is_file():
            return []
        return [json.loads(line) for line in path.read_text("utf-8").splitlines()]

    def lines(self) -> list[str]:
        """The words of each call, in its order."""
        return [str(one["line"]) for one in self.calls()]

    def project(self, name: str) -> Path:
        """The folder of the project `name`, there."""
        folder = self.root / name
        folder.mkdir(exist_ok=True)
        return folder

    @property
    def installs(self) -> Path:
        """Claude Code's list of installed plugins."""
        return self.profile / "plugins" / "installed_plugins.json"

    def listed(self, *rows: tuple[str, Path | None, str]) -> None:
        """Write Claude Code's list of installs of `lem@lem`, one row for each (scope, project,
        version)."""
        self.installs.write_text(self.list_of(*rows), "utf-8")

    def list_of(self, *rows: tuple[str, Path | None, str]) -> str:
        """Claude Code's list of installs of `lem@lem`, one row for each (scope, project,
        version)."""
        entries = [
            {
                "scope": scope,
                "installPath": str(self.profile / "cache" / scope / version),
                "version": version,
                **({} if project is None else {"projectPath": str(project)}),
            }
            for scope, project, version in rows
        ]
        return json.dumps({"version": 2, "plugins": {"lem@lem": entries}})

    def marketplace(self, ref: str, repo: str = "pySilver/lem") -> None:
        """Claude Code's known marketplace `lem` from the GitHub repository `repo`, whose clone
        names the release `ref` for the plugin `lem`."""
        clone = self.profile / "plugins" / "marketplaces" / "lem"
        (clone / ".claude-plugin").mkdir(parents=True, exist_ok=True)
        manifest = {"plugins": [{"name": "lem", "source": {"ref": ref}}]}
        (clone / ".claude-plugin" / "marketplace.json").write_text(
            json.dumps(manifest), "utf-8"
        )
        known = {
            "lem": {
                "source": {"source": "github", "repo": repo},
                "installLocation": str(clone),
            }
        }
        (self.profile / "plugins" / "known_marketplaces.json").write_text(
            json.dumps(known), "utf-8"
        )

    def keg(self, version: str) -> Path:
        """The package folder of Lem's app as a Homebrew keg of `version`."""
        package = (
            self.root
            / "brew"
            / "Cellar"
            / "lem"
            / version
            / "libexec/lib/python3.14/site-packages/lem"
        )
        manifest = package / "data" / ".claude-plugin"
        manifest.mkdir(parents=True, exist_ok=True)
        (manifest / "plugin.json").write_text(
            json.dumps({"name": "lem", "version": version}), "utf-8"
        )
        return package


def codex_list(version: str, source: str) -> str:
    """What `codex plugin list --json -m lem` prints for `lem@lem` at `version` from the Git
    marketplace at `source`."""
    plugin = {
        "pluginId": "lem@lem",
        "installed": True,
        "enabled": True,
        "version": version,
        "marketplaceSource": {"sourceType": "git", "source": source},
    }
    return json.dumps({"installed": [plugin]})


def codex_markets(source: str) -> str:
    """What `codex plugin marketplace list --json` prints for a marketplace `lem` at
    `source`."""
    market = {
        "name": "lem",
        "marketplaceSource": {"sourceType": "git", "source": source},
    }
    return json.dumps({"marketplaces": [market]})


def mac_of(
    app: str,
    claude: tuple[Claude, ...] = (),
    codex: Codex | None = None,
    *,
    keg: bool = True,
) -> Mac:
    """The facts of a Mac whose app is `app`, a Homebrew keg unless `keg` is false."""
    found = App(version=app, keg=keg, command="/opt/homebrew/opt/lem/bin/lem")
    return Mac(app=found, claude=claude, codex=codex)


def lines_of(steps: tuple[Step, ...]) -> list[str]:
    """Each step as the owner types it, in its folder for a project's."""
    return [one.typed for one in steps]
