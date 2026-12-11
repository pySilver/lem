"""Lem's own GitHub repository, and whether the source of a marketplace names it.

Lem's repository is the `repository` of the plugin manifest the app ships
(`.claude-plugin/plugin.json` under `lem.kernel.paths.root()`), so a fork that changes its
manifest takes its own marketplace for Lem's. A marketplace's source is the `source` of its entry
in Claude Code's list of known marketplaces or in a settings file's `extraKnownMarketplaces`: a
`github` source names a repository by its `repo`, a `git` or `url` source by its `url`. Only a
GitHub address over HTTPS or SSH names one; owner and name compare with no regard to case, and a
trailing `.git` or `/` does not count. A source of another kind (`directory`, `file`) or of another
host names none, and is never Lem's.
"""

from urllib.parse import urlsplit

import msgspec

from lem.kernel import paths
from lem.kernel.errors import Refusal

HOST = "github.com"
SCP = f"git@{HOST}:"
SCHEMES = frozenset(("https", "ssh"))
# `owner/name`: the two parts of a repository's path on GitHub.
PARTS = 2


class Manifest(msgspec.Struct, kw_only=True):
    """The one key of the plugin manifest read here."""

    repository: str | None = None


def lems() -> str:
    """`owner/name` of Lem's own GitHub repository, as the manifest the app ships names it;
    refused when it names none."""
    path = paths.root() / ".claude-plugin" / "plugin.json"
    try:
        named = msgspec.json.decode(path.read_bytes(), type=Manifest).repository
    except (OSError, msgspec.DecodeError) as error:
        raise Refusal(
            "uninstall-manifest",
            f"Lem cannot read its own GitHub repository from {path}: {error}",
            "the owner installs Lem again, then runs lem uninstall again",
        ) from error
    found = repository_at(named or "")
    if found is None:
        raise Refusal(
            "uninstall-manifest",
            f"{path} names no GitHub repository of Lem's, so Lem cannot tell its own "
            "marketplace from another of the same name",
            "the owner installs Lem again, then runs lem uninstall again",
        )
    return found


def is_lems(source: object, lem: str) -> bool:
    """Whether a marketplace's `source` names the repository `lem` (`owner/name`)."""
    named = repository_of(source)
    return named is not None and named.lower() == lem.lower()


def repository_of(source: object) -> str | None:
    """`owner/name` of the GitHub repository a marketplace's `source` names, else None."""
    if not isinstance(source, dict):
        return None
    kind = source.get("source")
    if kind == "github":
        repo = source.get("repo")
        return path_of(repo) if isinstance(repo, str) else None
    url = source.get("url")
    if kind in {"git", "url"} and isinstance(url, str):
        return repository_at(url)
    return None


def repository_at(address: str) -> str | None:
    """`owner/name` of a GitHub address over HTTPS or SSH, else None."""
    if address.startswith(SCP):
        return path_of(address.removeprefix(SCP))
    try:
        parts = urlsplit(address)
    except ValueError:
        return None
    if parts.query or parts.fragment:
        return None
    if parts.scheme not in SCHEMES or parts.hostname != HOST:
        return None
    return path_of(parts.path)


def path_of(path: str) -> str | None:
    """`owner/name` of a repository's path on GitHub, with no `/` at either end and no `.git`;
    None when it is not two parts."""
    trimmed = path.strip("/")
    if trimmed.lower().endswith(".git"):
        trimmed = trimmed[: -len(".git")]
    names = trimmed.split("/")
    if len(names) != PARTS or not all(names):
        return None
    return trimmed


def said(source: object) -> str:
    """A marketplace's source in the owner's words: the repository or the address it names,
    else its path, else its kind."""
    named = repository_of(source)
    if named is not None:
        return named
    if not isinstance(source, dict):
        return "a source of no known kind"
    for key in ("url", "repo", "path"):
        found = source.get(key)
        if isinstance(found, str):
            return found
    kind = source.get("source")
    return (
        f"a source of the kind {kind}"
        if isinstance(kind, str)
        else "a source of no known kind"
    )
