"""The pages of the Plannotator port, on a stand-in `plannotator`: the environment every page
starts with, `--tailscale` only for a second Mac, the heading of its own, the open that gets no
address, and each end read as a typed record."""

import json
import os
import subprocess
from pathlib import Path

import msgspec
import pytest

from lem.adapters.plannotator import PlannotatorCli
from lem.adapters.plannotator_run import page_environment
from lem.kernel.errors import Fault, Refusal
from lem.ports.faults import Unanswered
from lem.ports.plannotator import PageFile
from lem.ports.plannotator_facts import Fact, Facts, FactsGiven
from lem.ports.plannotator_interview import Interview, Interviewed, Option, Question
from lem.ports.plannotator_pages import Annotated, Approved, Dismissed
from unit.plannotator.stand_in import READY, StandIn

CRITERIA = "# Criteria\n\n1. A page starts with sharing off.\n"
APPROVED = '{"decision":"approved","annotationCount":0,"target":"/abs/doc.md"}\n'
# What a page prints on its errors before its decision (a run of 0.29.17, 2026-12-03).
STARTED = (
    "Resolved: /abs/doc.md\n\n  Plannotator session ready: http://localhost:61201\n"
)
INTERVIEW = Interview(
    title="Which one",
    questions=(
        Question(
            id="q1",
            prompt="Which page?",
            answer_mode="single",
            options=(Option(id="a", label="A"), Option(id="b", label="B")),
        ),
    ),
)
FACTS = Facts(
    title="The facts", facts=(Fact(id="f1", text="One"), Fact(id="f2", text="Two"))
)


@pytest.fixture
def stand_in(tmp_path: Path) -> StandIn:
    """A stand-in of its own for each case."""
    return StandIn(tmp_path)


def where(stand_in: StandIn, name: str = "criteria") -> PageFile:
    """The task's folder of pages, and the page's name."""
    return PageFile(folder=str(stand_in.pages), name=name)


def ending(stand_in: StandIn, key: str, out: str) -> None:
    """The stand-in's page for `key`: ready at once, then `out` and an exit 0."""
    stand_in.play({key: {"ready": READY, "out": out, "err": STARTED}})


def environ_of(stand_in: StandIn) -> dict[str, str]:
    """The `PLANNOTATOR_` variables the stand-in's one call ran with."""
    (call,) = stand_in.calls()
    found = call["environ"]
    assert isinstance(found, dict)
    return found


def args_of(stand_in: StandIn) -> list[str]:
    """The arguments of the stand-in's one call."""
    (call,) = stand_in.calls()
    found = call["args"]
    assert isinstance(found, list)
    return found


def test_a_page_runs_with_sharing_off_and_in_local_mode_whatever_the_shell_says(
    stand_in: StandIn,
) -> None:
    ending(stand_in, "annotate", APPROVED)
    shell = {
        "PLANNOTATOR_REMOTE": "1",
        "PLANNOTATOR_SHARE": "on",
        "PLANNOTATOR_PORT": "9999",
        "PLANNOTATOR_URL_HOST": "elsewhere.example",
        "PLANNOTATOR_DATA_DIR": "/tmp/plannotator-data",
    }
    port = stand_in.adapter(**shell)
    page = port.annotate(where(stand_in), CRITERIA, tailscale=False)
    environ = environ_of(stand_in)
    assert environ == {
        "PLANNOTATOR_DATA_DIR": "/tmp/plannotator-data",
        "PLANNOTATOR_SHARE": "disabled",
        "PLANNOTATOR_REMOTE": "0",
        "PLANNOTATOR_TAILSCALE": "0",
        "PLANNOTATOR_BROWSER": "none",
        "PLANNOTATOR_READY_FILE": str(Path(page.document).parent / "ready.jsonl"),
    }
    assert page.url == "http://localhost:61201"


def test_the_page_environment_keeps_every_other_variable() -> None:
    made = page_environment(
        {"PATH": "/bin", "SSH_TTY": "/dev/ttys001", "PLANNOTATOR_SHARE": "on"},
        Path("/tmp/ready.jsonl"),
    )
    assert made["PATH"] == "/bin"
    assert made["SSH_TTY"] == "/dev/ttys001"
    assert made["PLANNOTATOR_SHARE"] == "disabled"
    assert made["PLANNOTATOR_REMOTE"] == "0"


def test_a_page_for_this_mac_starts_without_tailscale_though_the_shell_sets_it(
    stand_in: StandIn,
) -> None:
    ending(stand_in, "annotate", APPROVED)
    port = stand_in.adapter(PLANNOTATOR_TAILSCALE="1")
    page = port.annotate(where(stand_in), CRITERIA, tailscale=False)
    assert args_of(stand_in) == ["annotate", page.document, "--gate", "--json"]
    assert environ_of(stand_in)["PLANNOTATOR_TAILSCALE"] == "0"


def test_a_page_for_a_second_mac_starts_with_tailscale(stand_in: StandIn) -> None:
    ending(stand_in, "annotate", APPROVED)
    page = stand_in.adapter().annotate(where(stand_in), CRITERIA, tailscale=True)
    assert args_of(stand_in) == [
        "annotate",
        page.document,
        "--gate",
        "--json",
        "--tailscale",
    ]


@pytest.mark.parametrize("kind", ["interview", "facts"])
def test_an_interview_or_facts_page_for_a_second_mac_is_refused_before_anything_starts(
    stand_in: StandIn, kind: str
) -> None:
    port = stand_in.adapter()
    with pytest.raises(Refusal) as refused:
        if kind == "interview":
            port.interview(where(stand_in), INTERVIEW, tailscale=True)
        else:
            port.facts(where(stand_in), FACTS, tailscale=True)
    assert refused.value.code == "plannotator-no-tailnet"
    assert "annotate page" in refused.value.fix
    assert stand_in.calls() == []
    assert not stand_in.pages.exists()


@pytest.mark.parametrize(
    "text",
    [
        "Criteria\n\n1. A page starts with sharing off.\n",
        "\n# Criteria\n",
        "#Criteria\n",
        "## Criteria\n",
    ],
)
def test_a_document_with_no_first_heading_is_a_fault_that_names_its_file(
    stand_in: StandIn, text: str
) -> None:
    with pytest.raises(Fault) as raised:
        stand_in.adapter().annotate(where(stand_in), text, tailscale=False)
    document = stand_in.pages / "criteria-1" / "criteria.md"
    assert str(raised.value).startswith(f"{document}: ")
    assert document.read_text() == text
    assert stand_in.calls() == []


def test_a_bundle_whose_title_is_only_spaces_is_a_fault_that_names_its_file(
    stand_in: StandIn,
) -> None:
    bundle = Interview(title="   ", questions=INTERVIEW.questions)
    with pytest.raises(Fault) as raised:
        stand_in.adapter().interview(where(stand_in, "ask"), bundle, tailscale=False)
    assert str(raised.value).startswith(f"{stand_in.pages / 'ask-1' / 'ask.json'}: ")
    assert stand_in.calls() == []


def test_each_page_gets_a_file_of_its_own(stand_in: StandIn) -> None:
    ending(stand_in, "annotate", APPROVED)
    port = stand_in.adapter()
    first = port.annotate(where(stand_in), CRITERIA, tailscale=False)
    second = port.annotate(where(stand_in), CRITERIA, tailscale=False)
    assert first.document == str(stand_in.pages / "criteria-1" / "criteria.md")
    assert second.document == str(stand_in.pages / "criteria-2" / "criteria.md")


def test_a_program_that_exits_before_its_page_is_ready_is_a_fault_with_its_words(
    stand_in: StandIn,
) -> None:
    stand_in.play({"annotate": {"err": "File not found: /abs/doc.md\n", "code": 1}})
    with pytest.raises(Unanswered) as raised:
        stand_in.adapter().annotate(where(stand_in), CRITERIA, tailscale=False)
    assert "exited 1 before its page was ready" in str(raised.value)
    assert "File not found: /abs/doc.md" in str(raised.value)


def test_a_program_that_gives_no_address_in_time_is_stopped_and_the_open_is_a_fault(
    stand_in: StandIn,
) -> None:
    stand_in.play({"annotate": {"sleep": 60}})
    found = stand_in.adapter()
    port = PlannotatorCli(checkout=found.checkout, environ=found.environ, ready_wait=1)
    with pytest.raises(Unanswered) as raised:
        port.annotate(where(stand_in), CRITERIA, tailscale=False)
    assert "gave no address in 1 s, and Lem stopped it" in str(raised.value)
    assert not running(stand_in)


def test_a_ready_line_lem_does_not_read_stops_the_program(stand_in: StandIn) -> None:
    stand_in.play({"annotate": {"ready": '{"address":"http://x"}', "sleep": 60}})
    with pytest.raises(Unanswered) as raised:
        stand_in.adapter().annotate(where(stand_in), CRITERIA, tailscale=False)
    assert "`url`" in str(raised.value)
    assert not running(stand_in)


def running(stand_in: StandIn) -> bool:
    """Whether the stand-in's one process still runs."""
    (call,) = stand_in.calls()
    pid = call["pid"]
    assert isinstance(pid, int)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


@pytest.mark.parametrize(
    ("out", "end"),
    [
        (APPROVED, Approved()),
        (
            '{"decision":"annotated","feedback":"Make it shorter.","annotationCount":1}\n',
            Annotated(feedback="Make it shorter."),
        ),
        ('{"decision":"dismissed","target":"/abs/doc.md"}\n', Dismissed()),
    ],
)
def test_the_owner_s_decision_on_a_question_page_comes_back_typed(
    stand_in: StandIn, out: str, end: Approved | Annotated | Dismissed
) -> None:
    ending(stand_in, "annotate", out)
    port = stand_in.adapter()
    page = port.annotate(where(stand_in), CRITERIA, tailscale=False)
    assert port.annotated(page, 10) == end


def test_the_owner_s_pick_on_an_interview_page_comes_back_for_its_question(
    stand_in: StandIn,
) -> None:
    answer = {
        "questionId": "q1",
        "selectedOptionIds": ["a"],
        "customAnswer": "",
        "answer": "A",
        "completed": True,
    }
    out = {
        "decision": "submitted",
        "stage": "interview",
        "result": {"stage": "interview", "title": "Which one", "answers": [answer]},
    }
    ending(stand_in, "setup-goal interview", json.dumps(out) + "\n")
    port = stand_in.adapter()
    page = port.interview(where(stand_in, "ask"), INTERVIEW, tailscale=False)
    assert args_of(stand_in) == ["setup-goal", "interview", page.document, "--json"]
    assert json.loads(Path(page.document).read_text())["title"] == "Which one"
    end = port.interviewed(page, 10)
    assert isinstance(end, Interviewed)
    (picked,) = end.answered.answers
    assert (picked.question_id, picked.selected_option_ids) == ("q1", ("a",))


def test_the_owner_s_facts_come_back_accepted_and_edited(stand_in: StandIn) -> None:
    facts = [
        {"id": "f1", "text": "One", "accepted": True, "removed": False},
        {"id": "f2", "text": "Two, edited", "accepted": False, "removed": False},
    ]
    out = {
        "decision": "submitted",
        "stage": "facts",
        "result": {"stage": "facts", "facts": facts, "factsMarkdown": "# Facts"},
    }
    ending(stand_in, "setup-goal facts", json.dumps(out) + "\n")
    port = stand_in.adapter()
    page = port.facts(where(stand_in, "facts"), FACTS, tailscale=False)
    end = port.checked(page, 10)
    assert isinstance(end, FactsGiven)
    assert [(one.id, one.text, one.accepted) for one in end.checked.facts] == [
        ("f1", "One", True),
        ("f2", "Two, edited", False),
    ]


def test_a_page_that_still_runs_has_no_end_and_its_stop_ends_it(
    stand_in: StandIn,
) -> None:
    stand_in.play({"annotate": {"ready": READY, "sleep": 60, "out": APPROVED}})
    port = stand_in.adapter()
    page = port.annotate(where(stand_in), CRITERIA, tailscale=False)
    assert port.annotated(page, 0) is None
    port.stop(page)
    assert not running(stand_in)
    with pytest.raises(Unanswered) as raised:
        port.annotated(page, 1)
    assert "ended with no decision" in str(raised.value)


def test_a_decided_page_of_an_earlier_command_is_read_and_left_whose_pid_runs_again(
    stand_in: StandIn,
) -> None:
    ending(stand_in, "annotate", APPROVED)
    opener = stand_in.adapter()
    page = opener.annotate(where(stand_in), CRITERIA, tailscale=False)
    assert opener.annotated(page, 10) == Approved()
    # Another process now has the page's id, in a group of its own as a page's program is.
    other = subprocess.Popen(["sleep", "60"], start_new_session=True)
    try:
        reused = msgspec.structs.replace(page, pid=other.pid)
        later = stand_in.adapter()
        assert later.annotated(reused, 0) == Approved()
        later.stop(reused)
        assert other.poll() is None
    finally:
        other.kill()
        other.wait()


def test_a_decision_renamed_by_a_release_fails_and_names_decision(
    stand_in: StandIn,
) -> None:
    ending(stand_in, "annotate", '{"outcome":"approved","annotationCount":0}\n')
    port = stand_in.adapter()
    page = port.annotate(where(stand_in), CRITERIA, tailscale=False)
    with pytest.raises(Unanswered) as raised:
        port.annotated(page, 10)
    assert "`decision`" in str(raised.value)
    assert f"plannotator annotate {page.document} --gate --json" in str(raised.value)


def test_the_version_is_read_as_its_numbers(stand_in: StandIn) -> None:
    stand_in.play({"--version": {"out": "plannotator 0.29.17\n"}})
    found = stand_in.adapter().version()
    assert (found.text, found.parts) == ("0.29.17", (0, 29, 17))
    stand_in.play({"--version": {"out": "something else\n"}})
    with pytest.raises(Unanswered):
        stand_in.adapter().version()


def test_no_plannotator_on_the_path_is_a_refusal_that_names_the_install(
    tmp_path: Path,
) -> None:
    port = PlannotatorCli(checkout=tmp_path, environ={"PATH": str(tmp_path)})
    with pytest.raises(Refusal) as refused:
        port.version()
    assert "https://plannotator.ai/install.sh" in refused.value.fix
