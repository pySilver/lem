"""Codex seat identity, CLI provenance, and visibility of the native agent's public text."""

import json
import shlex
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from lem.adapters import (
    codex_plugins,
    codex_rollout,
    codex_server,
    codex_start,
    codex_talk,
    codex_tokens,
    codex_turns,
    harness_codex,
)
from lem.addons.scan import transcripts as scan_transcripts
from lem.app import harnesses
from lem.hooks import codex_transcript
from lem.kernel import paths
from lem.kernel.errors import Refusal
from lem.ports.harness import Seat, Transcript
from lem.ports.place import Place
from lem.store import places, sessions

if TYPE_CHECKING:
    from collections.abc import Iterable

THREAD = "53063d76-cdb5-47dd-9539-fc713b60465e"
# A Codex lead's rollout in the form of codex-cli 0.176.0, with made-up words and ids.
ROLLOUT_FIXTURE = (
    Path(__file__).resolve().parents[2]
    / "fixtures/codex/rollout-typed-and-queued.jsonl"
)
FIXTURE_THREAD = "019b0d1e-5a00-7d81-b2f6-0000000000a1"
STAMP = "2026-12-10T02:00:00Z"
ROOT = Path(__file__).resolve().parents[3]
# The refusal of a Codex launch while Codex will skip Lem's PreToolUse hook, the `reach` hook
# that holds the reach rule and the load fence (task 2 of the plan
# `2026-12-12-codex-seats-must-fix-left-open`).
REACH_HOOK_OFF = "codex-reach-hook-off"


def record(kind: str, **fields: object) -> str:
    return json.dumps({"timestamp": STAMP, "type": kind, "payload": fields}) + "\n"


def prompt(turn: str, words: str, trigger: str) -> str:
    return record(
        "event_msg",
        type="task_started",
        turn_id=turn,
        turn_attribution={"turn_trigger": trigger},
    ) + said(turn, words)


def said(turn: str, words: str) -> str:
    """A user text of `turn` with no start of its own: alone, a text of a turn whose start the
    rollout does not show; after the turn's first text, one typed into it while it ran."""
    return record(
        "response_item",
        type="message",
        role="user",
        content=[{"type": "input_text", "text": words}],
        internal_chat_message_metadata_passthrough={
            "turn_id": turn,
            "content_item_kinds": ["user.text"],
            "content_item_metadata": [{"provenance": {"type": "user"}}],
        },
    )


def reply(words: str) -> str:
    return record(
        "response_item",
        type="message",
        role="assistant",
        phase="final_answer",
        content=[{"type": "output_text", "text": words}],
    )


def rollout(root: Path, lines: Iterable[str]) -> Path:
    folder = root / "sessions/2026/12/10"
    folder.mkdir(parents=True)
    path = folder / f"rollout-2026-12-10T02-00-00-{THREAD}.jsonl"
    meta = record("session_meta", id=THREAD, thread_source="user", source="cli")
    path.write_text(meta + "".join(lines))
    return path


def test_a_queue_wake_cannot_be_an_owner_even_with_the_same_words(
    tmp_path: Path,
) -> None:
    launch = "Read /temporary/.lem/state/tasks/fix-it/session.md and follow it."
    path = rollout(
        tmp_path,
        [
            prompt("first", launch, "user"),
            prompt("queued", "ship", "queue"),
            prompt("owner", "ship", "user"),
            prompt("unclear", "wait", "other"),
        ],
    )
    turns = codex_turns.CodexTurns()
    assert turns.origin(path, "first", launch) == "machine"
    assert turns.origin(path, "queued", "ship") == "machine"
    assert turns.origin(path, "owner", "ship") == "person"
    assert turns.origin(path, "owner", "different") == "unseen"
    assert turns.origin(path, None, "ship") == "unseen"
    assert turns.origin(path, "unclear", "wait") == "unseen"
    # The trial's shapes (codex-cli 0.177.1, 2026-12-11), with made-up words: a word typed into
    # the running launch turn, and into a turn a queued line started, is the owner's; Lem's
    # words typed in the same way stay Lem's, and a turn whose start the rollout does not show
    # stays unknown.
    steered = rollout(
        tmp_path / "steered",
        [
            prompt("launch", launch, "user"),
            said("launch", "A1 B1"),
            prompt("inbox", "Plannotator Inbox: the answer is Yes", "queue"),
            said("inbox", "Yes"),
            prompt("merged", "The task is merged.", "queue"),
            said("merged", launch),
            said("lost", "first"),
            said("lost", "then this"),
        ],
    )
    assert turns.origin(steered, "launch", "A1 B1") == "person"
    assert turns.origin(steered, "inbox", "Yes") == "person"
    assert turns.origin(steered, "merged", launch) == "machine"
    assert turns.origin(steered, "lost", "then this") == "unseen"


def test_first_turn_requires_independent_evidence_and_unknown_root_refuses(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = rollout(
        tmp_path,
        [prompt("first", "Fix the basket.", "user"), reply("I checked the basket.")],
    )
    environ = {"CODEX_HOME": str(tmp_path), "CODEX_THREAD_ID": THREAD}
    monkeypatch.setattr(codex_start, "typed_first", lambda _: False)
    assert codex_turns.CodexTurns().origin(path, "first", "Fix the basket.") == "unseen"
    with pytest.raises(Refusal, match="first turn"):
        codex_talk.talk(environ)
    monkeypatch.setattr(codex_start, "typed_first", lambda _: True)
    assert [(turn.who, turn.text) for turn in codex_talk.talk(environ)] == [
        ("owner", "Fix the basket."),
        ("lem", "I checked the basket."),
    ]
    with pytest.raises(Refusal, match="no Codex thread"):
        codex_talk.talk({**environ, "CODEX_THREAD_ID": "../other"})


def test_talk_uses_only_the_named_root_and_skips_a_reply_to_a_queued_turn(
    tmp_path: Path,
) -> None:
    path = rollout(
        tmp_path,
        [
            prompt("queued", "Hello", "queue"),
            reply("Machine reply"),
            prompt("two", "Hello", "user"),
            reply("Public reply"),
            record("response_item", type="reasoning", summary="Private"),
            record("response_item", type="function_call_output", output="not public"),
        ],
    )
    talk = codex_talk.talk({"CODEX_HOME": str(tmp_path), "CODEX_THREAD_ID": THREAD})
    assert [(turn.who, turn.text) for turn in talk] == [
        ("owner", "Hello"),
        ("lem", "Public reply"),
    ]
    assert codex_transcript.last_text(str(path)) == "Public reply"
    path.write_text(path.read_text().replace('"source": "cli"', '"source": "exec"'))
    with pytest.raises(Refusal, match="no unique root CLI transcript"):
        codex_talk.talk({"CODEX_HOME": str(tmp_path), "CODEX_THREAD_ID": THREAD})


def test_usage_counts_the_newest_total_once_and_keeps_unread_files_visible(
    tmp_path: Path,
) -> None:
    count = record(
        "event_msg",
        type="token_count",
        info={
            "total_token_usage": {
                "input_tokens": 100,
                "cached_input_tokens": 65,
                "cache_write_input_tokens": 5,
                "output_tokens": 16,
            }
        },
    )
    path = rollout(
        tmp_path,
        [count, count, "{broken}\n", record("event_msg", type="task_complete")],
    )
    one = Transcript(path=str(path), claude=THREAD, agent="codex")
    gone = Transcript(path=str(tmp_path / "gone"), claude="gone", agent="codex")
    usage = codex_tokens.tokens((one, one, gone))
    assert (usage.input, usage.cache_read, usage.cache_write, usage.output) == (
        30,
        65,
        5,
        16,
    )
    assert (usage.sessions, usage.missing, usage.unread) == (1, 1, 1)
    signs = codex_rollout.signs(path)
    assert signs.turn == "ended" and signs.ended == signs.sign
    assert not signs.read


def test_task_launch_keeps_model_effort_task_and_checkout_as_literal_words(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    checkout = tmp_path / "owner's work"
    folder = tmp_path / "plugin with space"
    brief = checkout / ".lem/state/tasks/fix-it/session.md"
    place = Place(checkout=checkout, home=tmp_path, environ={})
    monkeypatch.setattr(codex_plugins, "installed", lambda *_: folder)
    seat = Seat(agent="codex", model="chosen-model", effort="high")
    words = shlex.split(
        harness_codex.bind(place).launch(seat, str(brief), checkout, None)
    )
    assert words == [
        f"LEM_HOOK_BIN={Path(sys.executable).with_name('lem-hook')}",
        f"LEM_PLUGIN_ROOT={folder}",
        "LEM_AGENT=codex",
        "LEM_TASK=fix-it",
        "LEM_SEAT=codex/chosen-model:high",
        "LEM_LAUNCH=1",
        "codex",
        "--no-daemon",
        "--cd",
        str(checkout),
        "--model",
        "chosen-model",
        "-c",
        "model_reasoning_effort=high",
        "-c",
        'shell_environment_policy.set.LEM_LAUNCH=""',
        f"Read {brief} and follow it.",
    ]


def test_criterion_13_a_codex_plugin_older_than_the_app_opens_with_hooks_through_the_opt_link(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The plan live-sessions-take-a-new-release-without-a-stop, criterion 13: the next phase of
    a Codex task whose Codex plugin is older than the app opens, with no refusal, and its
    `LEM_HOOK_BIN` names the app's `lem-hook` through Homebrew's `opt` link, which an upgrade
    moves, so that the session's hooks still find an app after the upgrade removes the keg.
    A link to the folder of this Python stands in for Homebrew's."""
    checkout = tmp_path / "repo"
    folder = tmp_path / "codex-plugin"
    (folder / ".codex-plugin").mkdir(parents=True)
    (folder / ".codex-plugin" / "plugin.json").write_text(
        json.dumps({"name": "lem", "version": "0.0.1"})
    )
    monkeypatch.setattr(codex_plugins, "installed", lambda *_: folder)
    hook = Path(sys.executable).with_name("lem-hook").resolve()
    link = tmp_path / "opt" / "lem"
    link.parent.mkdir()
    link.symlink_to(hook.parents[1], target_is_directory=True)
    monkeypatch.setattr(paths, "OPT", (link,), raising=False)
    brief = checkout / ".lem/state/tasks/fix-it/session.md"
    place = Place(checkout=checkout, home=tmp_path, environ={})
    seat = Seat(agent="codex", model="chosen-model", effort="high")
    words = shlex.split(
        harness_codex.bind(place).launch(seat, str(brief), checkout, paths.root())
    )
    assert words[:2] == [
        f"LEM_HOOK_BIN={link / hook.parent.name / hook.name}",
        f"LEM_PLUGIN_ROOT={folder}",
    ]
    assert f"Read {brief} and follow it." in words


def listed_hooks(folder: Path, reach: dict[str, object] | None) -> bytes:
    """Codex's answer to `hooks/list` for the checkout: each hook of Lem's `hooks/codex.json`,
    by its event as Codex names it and its command, trusted and on, from the plugin in
    `folder`; the `reach` hook of `preToolUse` with the fields of `reach` over those, or left
    out when `reach` is None."""
    manifest = json.loads((ROOT / "hooks" / "codex.json").read_text())["hooks"]
    found: list[dict[str, object]] = []
    for event, entries in manifest.items():
        for entry in entries:
            for hook in entry["hooks"]:
                one: dict[str, object] = {
                    "command": hook["command"],
                    "eventName": event[0].lower() + event[1:],
                    "pluginId": "lem@lem",
                    "enabled": True,
                    "trustStatus": "trusted",
                    "sourcePath": str(folder / "hooks" / "codex.json"),
                }
                if event == "PreToolUse":
                    if reach is None:
                        continue
                    one.update(reach)
                found.append(one)
    return json.dumps({"data": [{"cwd": "/repo", "hooks": found}]}).encode()


@pytest.mark.parametrize(
    "reach",
    [
        None,
        {"enabled": False},
        {"trustStatus": "untrusted"},
        {"enabled": False, "trustStatus": "untrusted"},
    ],
)
def test_a_codex_lead_opens_only_with_lems_reach_hook_trusted_and_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, reach: dict[str, object] | None
) -> None:
    """Criterion 2 of `docs/plans/2026-12-12-codex-seats-must-fix-left-open.md`: a Codex lead
    whose PreToolUse hook Codex will skip runs `apply_patch` with no reach rule, so its launch
    and its hand-over refuse, with a code of their own that names the hook and the step in
    `/hooks`, while Lem's `reach` hook of `preToolUse` is absent, off or not trusted; with
    both hooks trusted and on, the same launch opens."""
    checkout = tmp_path / "repo"
    folder = tmp_path / "codex-plugin"
    (folder / ".codex-plugin").mkdir(parents=True)
    (folder / ".codex-plugin" / "plugin.json").write_text(
        json.dumps({"name": "lem", "version": "0.0.1"})
    )
    brief = checkout / ".lem/state/tasks/fix-it/session.md"
    place = Place(checkout=checkout, home=tmp_path, environ={})
    seat = Seat(agent="codex", model="chosen-model", effort="high")
    answer = {"now": listed_hooks(folder, {})}

    def query(_cwd: Path, _env: object, method: str, _args: object) -> bytes:
        assert method == "hooks/list"
        return answer["now"]

    monkeypatch.setattr(codex_server, "query", query)
    harness = harness_codex.bind(place)
    words = shlex.split(harness.launch(seat, str(brief), checkout, None))
    assert f"LEM_PLUGIN_ROOT={folder}" in words
    assert harness.plugin_release(folder) == "0.0.1"
    answer["now"] = listed_hooks(folder, reach)
    for step in (
        lambda: harness.launch(seat, str(brief), checkout, None),
        lambda: harness.plugin_release(folder),
    ):
        with pytest.raises(Refusal) as refused:
            step()
        assert refused.value.code == REACH_HOOK_OFF, refused.value.code
        assert "PreToolUse" in f"{refused.value.why} {refused.value.fix}"
        assert "/hooks" in refused.value.fix


@pytest.mark.parametrize(
    ("extra", "expected"),
    [
        ([], True),
        (["-C", "/my repo", "--no-daemon"], True),
        (["resume", THREAD], False),
        (["--model", "m", "machine-supplied"], False),
        (["-C"], False),
    ],
)
def test_only_a_known_interactive_command_can_attest_the_first_turn(
    extra: list[str], *, expected: bool
) -> None:
    assert codex_start.without_prompt(["/opt/bin/codex", *extra]) is expected


def test_a_session_line_of_the_release_before_reads_as_claude_codes_beside_a_codex_rollout(
    tmp_path: Path,
) -> None:
    checkout = tmp_path / "repo"
    (checkout / ".git").mkdir(parents=True)
    places.state_of(checkout)
    folder = checkout / places.STATE / "tasks" / "fix-it"
    folder.mkdir(parents=True)
    talk = tmp_path / "claude.jsonl"
    launch = "Read /repo/.lem/state/tasks/fix-it/session.md and follow it."
    talk.write_text(
        json.dumps({"type": "user", "message": {"role": "user", "content": launch}})
        + "\n"
    )
    rollout = ROLLOUT_FIXTURE
    # the line as Lem 0.4.27 writes it, with no `agent`; then a Codex lead's line, logged under
    # this task, whose rollout's launch line names another task
    old = {
        "v": 1,
        "at": "2026-12-10T01:00:00Z",
        "source": "startup",
        "claude": "c-old",
        "transcript": str(talk),
        "pane": "P0",
        "task": "fix-it",
    }
    codex = {
        **old,
        "claude": FIXTURE_THREAD,
        "transcript": str(rollout),
        "agent": "codex",
    }
    (folder / sessions.SESSIONS).write_text(f"{json.dumps(old)}\n{json.dumps(codex)}\n")
    scanned = scan_transcripts.transcripts_of(checkout / places.STATE, None)
    assert [(one.path, one.task, one.claude) for one in scanned] == [
        (str(talk), "fix-it", "c-old"),
        (str(rollout), "export-notes-in-order", FIXTURE_THREAD),
    ]
    agents = harnesses.Harnesses(Place(checkout=checkout, home=tmp_path, environ={}))
    assert agents.transcripts("fix-it") == (
        Transcript(path=str(talk), claude="c-old", agent="claude"),
    )
    (found,) = agents.transcripts("export-notes-in-order")
    assert found == Transcript(path=str(rollout), claude=FIXTURE_THREAD, agent="codex")
    usage = agents.tokens((found,))
    # the rollout's newest total: 41000 in, 30000 of them from the cache, and 210 out
    assert (usage.input, usage.cache_read, usage.output, usage.sessions) == (
        11000,
        30000,
        210,
        1,
    )
