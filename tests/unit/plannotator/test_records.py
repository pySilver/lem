"""The port's records read what Plannotator 0.29.17 prints (the task's `plannotator-surface.md`,
read from its source and from runs of the program), read past a key it adds, and fail with an
error that names a key it renames or leaves out."""

import msgspec
import pytest

from lem.adapters.plannotator_ends import ANNOTATE, FACTS, INTERVIEW
from lem.adapters.plannotator_run import decoded
from lem.ports.faults import Unanswered
from lem.ports.plannotator_cards import CardList, CardReceipt
from lem.ports.plannotator_facts import FactsGiven
from lem.ports.plannotator_inbox import Capabilities, InboxStatus, Sent
from lem.ports.plannotator_interview import Interviewed
from lem.ports.plannotator_pages import Annotated, Approved, Dismissed, Ready
from lem.ports.plannotator_threads import ThreadRead
from unit.plannotator.stand_in import READY, status_of

APPROVED = '{"decision":"approved","annotationCount":0,"target":"/abs/doc.md"}'
ANNOTATED = '{"decision":"annotated","feedback":"# Notes\\n\\nfix it","annotationCount":1,"target":"/abs/doc.md","nothingToSend":true}'
DISMISSED = '{"decision":"dismissed","target":"/abs/doc.md"}'
INTERVIEWED = '{"decision":"submitted","stage":"interview","result":{"stage":"interview","title":"T","goalSlug":"g","answers":[{"questionId":"q1","selectedOptionIds":["a"],"customAnswer":"","answer":"A","completed":true}]}}'
FACTS_GIVEN = '{"decision":"submitted","stage":"facts","result":{"stage":"facts","facts":[{"id":"f1","text":"Fact one edited","accepted":true,"removed":false,"automatedVerification":true,"recommendedAutomatedVerification":false}],"factsMarkdown":"# Facts\\n\\n- Fact one edited"}}'
GOAL_DISMISSED = '{"decision":"dismissed","stage":"interview"}'
SENT = '{"message_id":"msg_1","thread_id":"msg_0","new_thread":false,"thread_name":"lem plannotator-port","project":{"id":"p1","name":"lem","root":"/r"},"questions":[{"key":"q-1","kind":"single","prompt":"Which?"}],"attachments":[],"superseded":[],"replayed":false,"cursor":7,"url":"http://localhost:4600/t/msg_0"}'
THREAD = '{"thread":{"thread_id":"msg_0","subject":"S","thread_name":"lem plannotator-port","resolved_at":null,"project":{"id":"p1","name":"lem","root":"/r"},"message_count":2,"participants":[],"open_questions":[],"messages":[{"id":"msg_0","author":{"kind":"agent","name":"Lem"},"created_at":"2026-12-03T10:00:00Z","reply_to":null,"body":"Which one?"},{"id":"msg_1","author":{"kind":"person"},"created_at":"2026-12-03T10:05:00Z","reply_to":"msg_0","body":"B"}],"earlier":[]},"window":{"limit":10,"full":2,"lines":0,"left_out":0,"newest":2,"expanded":0},"cursor":9,"url":"http://localhost:4600/t/msg_0"}'
CARD = '{"card":{"id":"crd_1","project_id":"p1","title":"Plannotator port","column":"in_progress","you":null,"said":"building","threads":[],"prs":[],"agent":"Lem","created_at":"2026-12-03T10:00:00Z","created_by":"Lem","moved_at":"2026-12-03T10:00:00Z","moved_by":"Lem"}}'
CARDS = '{"project":{"id":"p1","name":"lem"},"cards":[{"id":"crd_1","project_id":"p1","title":"Plannotator port","column":"todo"}],"total":1}'
CAPABILITIES = (
    '{"text":"Board: on","capabilities":{"board":{"on":true},"checklist":{"on":false}}}'
)


def test_each_end_of_an_annotate_page_reads_as_its_record() -> None:
    assert ANNOTATE.decode(APPROVED) == Approved()
    assert ANNOTATE.decode(ANNOTATED) == Annotated(feedback="# Notes\n\nfix it")
    assert ANNOTATE.decode(DISMISSED) == Dismissed()


def test_each_end_of_an_interview_or_a_facts_page_reads_as_its_record() -> None:
    interviewed = INTERVIEW.decode(INTERVIEWED)
    assert isinstance(interviewed, Interviewed)
    answer = interviewed.answered.answers[0]
    assert (answer.question_id, answer.selected_option_ids, answer.answer) == (
        "q1",
        ("a",),
        "A",
    )
    given = FACTS.decode(FACTS_GIVEN)
    assert isinstance(given, FactsGiven)
    assert given.checked.facts[0].text == "Fact one edited"
    assert INTERVIEW.decode(GOAL_DISMISSED) == Dismissed()
    assert FACTS.decode(GOAL_DISMISSED) == Dismissed()


def test_the_ready_line_the_inbox_and_the_cards_read_as_their_records() -> None:
    assert msgspec.json.decode(READY, type=Ready) == Ready(url="http://localhost:61201")
    sent = msgspec.json.decode(SENT, type=Sent)
    assert (sent.message_id, sent.thread_id, sent.new_thread) == (
        "msg_1",
        "msg_0",
        False,
    )
    thread = msgspec.json.decode(THREAD, type=ThreadRead).thread
    assert [(one.author.kind, one.body) for one in thread.messages] == [
        ("agent", "Which one?"),
        ("person", "B"),
    ]
    card = msgspec.json.decode(CARD, type=CardReceipt).card
    assert (card.id, card.column) == ("crd_1", "in_progress")
    assert msgspec.json.decode(CARDS, type=CardList).total == 1
    assert msgspec.json.decode(CAPABILITIES, type=Capabilities).capabilities.board.on


@pytest.mark.parametrize(
    "state", ["running", "stopped", "never_started", "not_answering"]
)
def test_the_inbox_status_reads_in_its_indented_form_in_each_state(state: str) -> None:
    said = status_of(state)
    assert said.count("\n") > 1
    found = msgspec.json.decode(said, type=InboxStatus)
    assert (found.state, found.running) == (state, state == "running")


@pytest.mark.parametrize(
    ("said", "shape", "key"),
    [
        ('{"outcome":"approved","annotationCount":0}', ANNOTATE, "decision"),
        (SENT.replace('"message_id"', '"messageId"'), Sent, "message_id"),
        (CARD.replace('"column"', '"lane"'), CardReceipt, "column"),
        (
            INTERVIEWED.replace('"selectedOptionIds"', '"selected"'),
            INTERVIEW,
            "selectedOptionIds",
        ),
    ],
)
def test_a_renamed_key_fails_with_an_error_that_names_it_and_the_command(
    said: str, shape: type[object] | msgspec.json.Decoder[object], key: str
) -> None:
    with pytest.raises(Unanswered) as raised:
        decoded(said, shape, "plannotator annotate /abs/doc.md --gate --json")
    assert f"`{key}`" in str(raised.value)
    assert "plannotator annotate /abs/doc.md --gate --json" in str(raised.value)


def test_a_key_plannotator_adds_is_read_past() -> None:
    added = APPROVED.replace("{", '{"reviewer":"someone",', 1)
    assert ANNOTATE.decode(added) == Approved()
