"""Each expert gets one brief and one verbatim answer, without launching an agent."""

import os
from pathlib import Path

import pytest

from fakes.command import lem
from fakes.repo import RealRepo, run_git, write
from lem.addons.experts import answers, ask, audience, record, seats
from lem.addons.experts.records import Asked, Brief
from lem.kernel.errors import Refusal
from lem.records.decisions import Answered
from lem.store.places import state_of

SELLER = ".lem/personas/seller.md"
PROFILE = ".lem/profile.md"
PERSON = b"# The seller\n\n## Who they are\n\nSells gifts.\n\n## What they want\n\nFast shipping.\n"
EXPLICIT = ("claude/fable:high", "codex/gpt-6.2-astra:high")


def test_brief_and_shared_pick(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {SELLER: PERSON, PROFILE: b"# Store\n"})
    saved = ask.ask(
        repo.checkout,
        Asked(
            question="Which store?",
            context="One export needs it.",
            options=("Redis", "Postgres"),
            files=(SELLER,),
            seats=EXPLICIT,
        ),
    )
    path = Path(saved.brief)
    text = path.read_text()
    assert text.index("## Who the code is for") < text.index("## Your answer")
    for phrase in (
        "Which store?",
        "One export needs it.",
        "1. Redis",
        "2. Postgres",
        str(repo.checkout / SELLER),
        str(repo.checkout / PROFILE),
        "Sells gifts.",
        "Weigh each option",
        "Read only. Change no file",
    ):
        assert phrase in text
    assert "Fast shipping." not in text
    assert not any(seat in text for seat in EXPLICIT)
    assert path.parent.parent.name == "experts"
    assert (
        run_git(repo.checkout, "status", "--porcelain", "--untracked-files=all") == ""
    )
    assert saved.ask == ("fable", "astra")
    first = Path(saved.answers["fable"])
    for bad in ("answer: Redis\nwhy: Existing", "pick: Memcached\nwhy: Existing"):
        first.write_text(bad)
        with pytest.raises(Refusal):
            record.record(repo.checkout, saved.folder, "fable")
    with pytest.raises(Refusal, match="no seat"):
        record.record(repo.checkout, saved.folder, "opus")
    exact = "pick: Redis\nwhy: Existing.\n"
    first.write_text(exact)
    half = record.record(repo.checkout, saved.folder, "fable")
    assert half.agree is None and half.waiting == ("astra",)
    with pytest.raises(Refusal, match="already"):
        record.record(repo.checkout, saved.folder, "fable")
    Path(saved.answers["astra"]).write_text(exact)
    whole = record.record(repo.checkout, saved.folder, "astra")
    assert not whole.waiting and whole.agree == "Redis"
    assert first.read_text() == exact


def test_a_tasks_question_lives_in_its_folder_and_gives_each_answer_its_agents_family(
    tmp_path: Path,
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {SELLER: PERSON, PROFILE: b"# Store\n"})
    state = state_of(repo.checkout)
    for slug in ("gift-note", "other-task"):
        (state / "tasks" / slug).mkdir(parents=True)
    asked = Asked(
        question="Which store?",
        options=("Redis", "Postgres"),
        seats=EXPLICIT,
        task="gift-note",
    )
    saved = ask.ask(repo.checkout, asked)
    assert Path(saved.dir).parent == state / "tasks" / "gift-note" / "experts"
    exact = "pick: Redis\nwhy: Existing.\n"
    for name in ("fable", "astra"):
        Path(saved.answers[name]).write_text(exact)
    record.record(repo.checkout, saved.folder, "fable", ("gift-note", "claude"))
    # the codex seat was answered by a claude agent: its family is unknown
    record.record(repo.checkout, saved.folder, "astra", ("gift-note", "claude"))
    found = answers.briefed(repo.checkout, saved.folder, "gift-note")
    assert (found.question, found.options) == ("Which store?", ("Redis", "Postgres"))
    assert found.answered == (
        Answered(family="claude", pick="Redis"),
        Answered(family="unknown", pick="Redis"),
    )
    for task in ("other-task", "no-such-task"):
        with pytest.raises(Refusal):
            answers.briefed(repo.checkout, saved.folder, task)
    # the same folder reached through a link in the task's folder is refused
    link = state / "tasks" / "other-task" / "experts"
    link.symlink_to(Path(saved.dir).parent)
    with pytest.raises(Refusal, match="expert folder"):
        answers.briefed(repo.checkout, saved.folder, "other-task")
    owners = ask.ask(repo.checkout, Asked(question="Which cache?", seats=EXPLICIT))
    with pytest.raises(Refusal, match="expert folder"):
        answers.briefed(repo.checkout, owners.folder, "gift-note")


def test_open_question_persists_words_and_never_picks(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {SELLER: PERSON})
    saved = ask.ask(repo.checkout, Asked(question="What works?", seats=EXPLICIT))
    text = Path(saved.brief).read_text()
    audience_end = text.index("## Your answer")
    audience_words = text[text.index("## Who the code is for") : audience_end]
    assert "The project has no profile" in audience_words
    assert "Sells gifts." in audience_words
    assert "Answer as an engineer." in audience_words
    first = Path(saved.answers["fable"])
    first.write_text("pick: Redis\nwhy: Example")
    with pytest.raises(Refusal, match="brief"):
        record.record(repo.checkout, saved.folder, "fable")
    exact = "answer: Use Redis\n with expiry.\nwhy: Existing."
    first.write_text(exact)
    recorded = record.record(repo.checkout, saved.folder, "fable")
    assert recorded.answers["fable"].answer == "Use Redis with expiry."
    assert recorded.agree is None
    assert first.read_text() == exact
    second = ask.ask(repo.checkout, Asked(question="What works?", seats=EXPLICIT))
    assert second.folder != saved.folder and Path(saved.brief).is_file()


def test_why_alone_on_its_line_records_the_reasons_after_it(tmp_path: Path) -> None:
    """Astra's real answer puts `why:` alone, between blank lines, before its list."""
    real = (Path(__file__).parents[3] / "fixtures/experts/astra.md").read_text()
    reasons = real.split("why:", 1)[1]
    repo = RealRepo.init(tmp_path / "repo", {SELLER: PERSON})
    opened = ask.ask(repo.checkout, Asked(question="How hard?", seats=EXPLICIT))
    Path(opened.answers["astra"]).write_text(real)
    told = record.record(repo.checkout, opened.folder, "astra").answers["astra"]
    assert told.answer == " ".join(real.split("\n", 1)[0][len("answer:") :].split())
    assert told.why == " ".join(reasons.split())
    assert told.why.startswith("- **Planner.** Keep the Claude lead.")
    picked = ask.ask(
        repo.checkout,
        Asked(question="Which store?", options=("Redis", "Postgres"), seats=EXPLICIT),
    )
    for name, head, pick in (
        ("fable", "pick: Redis", "Redis"),
        ("astra", "none fits", None),
    ):
        Path(picked.answers[name]).write_text(f"{head}\n\nwhy:{reasons}")
        recorded = record.record(repo.checkout, picked.folder, name).answers[name]
        assert (recorded.pick, recorded.none) == (pick, pick is None)
        assert recorded.why == told.why


def test_seat_names_and_unavailable_codex(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {SELLER: PERSON})
    monkeypatch.setattr("lem.settings.experts.answers", lambda agent, environ: False)
    single = ask.ask(repo.checkout, Asked(question="Which path?"))
    assert single.ask == ("fable",)
    assert "The owner asks one expert this question." in Path(single.brief).read_text()
    assert tuple(
        seat.name for seat in seats.chosen(repo.checkout, ("claude", "codex:high"))
    ) == (
        "fable",
        "astra",
    )
    for invalid in (
        ("claude-opus",),
        ("gemini/pro:high",),
        ("claude/opus:high", "claude/opus:low"),
    ):
        with pytest.raises(Refusal):
            seats.chosen(repo.checkout, invalid)
    monkeypatch.setattr("lem.settings.experts.answers", lambda agent, environ: True)
    write(
        repo.checkout,
        {
            ".lem/settings.toml": b'[seats]\nexperts = ["claude/opus:high", "codex/gpt-6.1-sol:xhigh"]\n'
        },
    )
    assert tuple(seat.name for seat in seats.chosen(repo.checkout, ())) == (
        "opus",
        "sol",
    )
    write(
        repo.checkout,
        {".lem/settings.local.toml": b'[seats]\nexperts = ["claude/sonnet:high"]\n'},
    )
    assert tuple(seat.name for seat in seats.chosen(repo.checkout, ())) == ("sonnet",)


def test_refusals_before_an_expert_folder_exists(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {".lem/personas/README.md": b"Index\n"})
    for invalid in (
        Asked(question=""),
        Asked(question="Choice?", options=("One",)),
        Asked(question="Choice?", options=("One", "One")),
        Asked(question="Read?", files=("absent",)),
    ):
        with pytest.raises(Refusal):
            ask.ask(repo.checkout, invalid)
    with pytest.raises(Refusal, match="no personas"):
        ask.ask(repo.checkout, Asked(question="What works?"))
    assert not (repo.checkout / ".lem/state/experts").exists()
    with pytest.raises(Refusal, match="invalid or absent"):
        record.record(repo.checkout, "../outside", "fable")


def test_persona_excerpt_uses_identity_first_and_ends_at_a_sentence() -> None:
    long = " ".join(("Word",) * audience.WHO_WORDS) + "."
    text = f"# Seller\n\n## Who they are\n\n{long} Another sentence.\n\n## What next\nUnrelated."
    assert audience.who_they_are(text, "seller") == ("Seller", long + " …")
    assert audience.who_they_are(
        "# Seller\n<!-- secret -->\n> A quote\n\nSells gifts.\n\nSomething else.",
        "seller",
    ) == ("Seller", "Sells gifts.")


def test_cli_envelope_and_no_bytecode(tmp_path: Path) -> None:
    repo = RealRepo.init(tmp_path / "repo", {SELLER: PERSON})
    ran = lem(
        "--repo",
        str(repo.checkout),
        "experts",
        "brief",
        "--question",
        "What works?",
        "--seat",
        "claude",
    )
    assert ran.code == 0, ran.stdout
    outcome = ran.result()
    assert isinstance(outcome, dict)
    assert outcome["experts"][0]["model"] is None
    assert outcome["experts"][0]["effort"] is None
    answer = Path(outcome["answers"]["fable"])
    answer.write_text("answer: A note.\nwhy: It fits.")
    received = lem(
        "--repo",
        str(repo.checkout),
        "experts",
        "record",
        "--folder",
        outcome["folder"],
        "--expert",
        "fable",
    )
    assert received.code == 0, received.stdout
    assert received.envelope()["ok"] is True
    assert not tuple(Path(ask.__file__).parent.glob("__pycache__"))
    assert str(repo.checkout) not in os.environ["HOME"]


@pytest.mark.parametrize(
    "bad", ("codex/sol:high/extra", "codex/sol/tool:high", "claude/opus:HIGH")
)
def test_invalid_explicit_expert_seat_is_refused_before_publication(
    tmp_path: Path, bad: str
) -> None:
    repo = RealRepo.init(tmp_path / "repo", {SELLER: PERSON})
    with pytest.raises(Refusal, match="--seat"):
        ask.ask(repo.checkout, Asked(question="Which path?", seats=(bad,)))
    assert not (repo.checkout / ".lem/state/experts").exists()


def test_expert_brief_passes_the_same_strict_input_to_the_addon(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import msgspec

    from lem.cli.experts import brief

    called = Asked(question="Which path?", seats=EXPLICIT)

    def capture(folder: Path, given: Asked) -> Brief:
        assert folder == tmp_path
        assert given is called
        raise Refusal("captured", "captured the input", "no fix")

    monkeypatch.setattr(brief, "folder", lambda: tmp_path)
    monkeypatch.setattr(brief.ask, "ask", capture)
    with pytest.raises(Refusal, match="captured"):
        brief.run(called)
    with pytest.raises(msgspec.ValidationError, match="unknown field"):
        msgspec.convert({"question": "Which path?", "extra": True}, Asked)
