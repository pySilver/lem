"""How long ago the owner gave his last input in agterm, as a pick by time reads it: the least
`idleMs` of the open windows, and unknown when no open window reports it. No agterm runs."""

import json
from datetime import timedelta
from subprocess import CompletedProcess

import pytest

from lem.app.asking import agterm_idle
from lem.hooks import agterm_process


@pytest.mark.parametrize(
    ("windows", "trees", "idle"),
    [
        (
            [{"id": "W1", "open": True}],
            {"W1": {"idleMs": 120000}},
            timedelta(minutes=2),
        ),
        (
            [{"id": "W1", "open": True}, {"id": "W2", "open": True}],
            {"W1": {"idleMs": 900000}, "W2": {}},
            timedelta(minutes=15),
        ),
        ([], {}, None),
        ([{"id": "W1", "open": True}], {"W1": {}}, None),
        ([{"id": "W1", "open": False}], {"W1": {"idleMs": 1}}, None),
    ],
    ids=[
        "one-window",
        "a-window-with-no-input-is-left-out",
        "no-window",
        "no-window-reports-its-input",
        "no-open-window",
    ],
)
def test_agterms_sample_counts_only_with_a_window_that_reports_its_input(
    monkeypatch: pytest.MonkeyPatch,
    windows: list[dict[str, object]],
    trees: dict[str, dict[str, object]],
    idle: timedelta | None,
) -> None:
    def run(
        _environ: object, words: tuple[str, ...], **_flags: object
    ) -> CompletedProcess[str]:
        found = (
            {"windows": windows} if words[0] == "window" else {"tree": trees[words[-1]]}
        )
        return CompletedProcess(words, 0, json.dumps({"ok": True, "result": found}), "")

    monkeypatch.setattr(agterm_process, "run", run)
    assert agterm_idle.idle({}) == idle
