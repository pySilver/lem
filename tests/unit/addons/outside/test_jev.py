"""Jev's spec and the decisions wire format, with an HTTP stand-in."""

import json
from typing import TYPE_CHECKING

import httpx
import pytest

from lem.addons.jev import client, questions
from lem.kernel.errors import Refusal

if TYPE_CHECKING:
    from lem.addons.jev.records import Request

NOUL = {"type": "noul", "instructions": "Is the work done?"}


def build(state: object = "facts", **asked: object) -> Request:
    """Validate the same bytes that go through the command."""
    spec = json.dumps({"state": state, "questions": asked or {"ready": NOUL}}).encode()
    return questions.build(questions.load("-", spec), "provider-model")


def test_state_shape_and_exact_byte_limit() -> None:
    for invalid in (None, {}, [], "", " ", True, 1):
        with pytest.raises(Refusal, match="state"):
            build(invalid)
    assert build(["one", "two"]).state == ["one", "two"]
    overhead = len(json.dumps({"ready": NOUL}).encode())
    room = questions.LIMIT_BYTES - overhead
    assert build("x" * room).state == "x" * room
    with pytest.raises(Refusal, match="bytes"):
        build("é" * (room // 2 + 1))
    prefix = len(json.dumps({"f": ""}).encode())
    assert build({"f": "é" * ((room - prefix) // 2)}).state
    with pytest.raises(Refusal, match="bytes"):
        build({"f": "é" * ((room - prefix) // 2 + 1)})


def test_provider_uses_only_jev_key_and_never_sends_during_check() -> None:
    reads: list[httpx.Request] = []

    def provider(request: httpx.Request) -> httpx.Response:
        reads.append(request)
        assert str(request.url) == "https://provider.invalid/decisions"
        assert request.headers["authorization"] == "Bearer test-key"
        assert json.loads(request.content)["state"] == {"where": "test"}
        return httpx.Response(200, json={"answers": {"ready": {"noul": 1}}})

    target = client.config({"JEV_API_URL": "https://provider.invalid/decisions"})
    asked = build({"where": "test"})
    transport = httpx.MockTransport(provider)
    other_key = {"OPENROUTER_API_KEY": "unused"}
    assert client.check(asked, target, other_key).key_from is None
    with pytest.raises(Refusal, match="JEV_API_KEY"):
        client.ask(asked, target, other_key, transport)
    assert reads == []
    assert client.ask(asked, target, {"JEV_API_KEY": "test-key"}, transport).answers[
        "ready"
    ]
    assert len(reads) == 1
    assert client.config({}).url == client.URL
    for invalid in ("none", "-1", "inf"):
        with pytest.raises(Refusal, match="JEV_TIMEOUT"):
            client.config({"JEV_TIMEOUT": invalid})
