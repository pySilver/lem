"""The release level: the checks that hold only once a release's version changed and `uv sync
--locked` installed it, which step 2 of "A release" in AGENTS.md runs. The installed package and
the running release say the plugin's version, the marketplace clones the release's tag over
HTTPS, and `BEFORE` names the previous tag. Neither a full run nor a landing runs this level:
on a task's branch the installed package may still say the release before, and a task's branch
is no release."""

import importlib.metadata
import json
from pathlib import Path

from lem.kernel import release
from unit.store.test_release_before import (
    row_c087_before_is_the_greatest_release_tag_below_the_version_of_plugin_json,
)

# The checkout this file is in, found from its own place: tests/release/ is two folders down.
ROOT = Path(__file__).resolve().parents[2]


def plugin_version() -> str:
    """The version the plugin's manifest names."""
    return json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]


def test_the_package_and_the_running_release_are_the_plugins_version() -> None:
    plugin = plugin_version()
    codex = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text())
    assert codex["version"] == plugin
    assert importlib.metadata.version("lem") == plugin
    assert release.running() == plugin


def test_the_marketplace_clones_the_release_tag_over_https() -> None:
    plugin = plugin_version()
    marketplace = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    (entry,) = [p for p in marketplace["plugins"] if p["name"] == "lem"]
    source = entry["source"]
    assert source["source"] == "url"
    assert source["url"].startswith("https://")
    assert source["url"].endswith(".git")
    assert source["ref"] == f"v{plugin}"
    assert entry["version"] == plugin


def test_before_names_the_previous_release_after_the_version_edit() -> None:
    row_c087_before_is_the_greatest_release_tag_below_the_version_of_plugin_json()
