"""The guide text at the points where the owner must act."""

from unit.guides.test_guides import CONFIG, NAV, ROOT, text_of


def guide(name: str) -> str:
    return " ".join(text_of(name).split())


def test_update_gives_task_recovery_and_no_steps_for_lem_03_or_https() -> None:
    """The owner's read of 2026-11-27: nobody but his own copies runs Lem 0.3, and the
    repository is open, so an update needs no key. `lem doctor` still names a folder of 0.3."""
    update = guide("update.md")
    assert "Lem 0.3" not in update
    assert "HTTPS" not in update
    recovery = update[update.index("## A task of an older release") :]
    assert "use the current record format" in recovery
    assert recovery.index("/lem drop") < recovery.index("/lem resume")


def test_update_hands_a_live_task_over_and_asks_no_restart_of_its_session() -> None:
    update = guide("update.md")
    assert "keeps its old plugin loaded" in update
    assert "refuses task commands" in update
    assert "start a new session with the matching plugin" in update
    live = update[update.index("## A live task at an update") :]
    live = live[: live.index("## A task of an older release")]
    assert "you do not restart the session" in live
    assert "`lem session next <task> --update`" in live
    assert "for the same phase of the task" in live
    assert live.index("waits until its builders") < live.index("writes `handoff.md`")


def test_standard_track_waits_for_the_owner_only_when_needed() -> None:
    flow = guide("flow.md")
    standard = flow.split("## The standard track", 1)[1].split(" ##", 1)[0]
    assert "your complete request" in standard
    assert "if the personas agree" in standard
    assert "If you are present" in standard
    assert (
        "an interview, a disputed criterion or a request from another person"
        in standard
    )
    chart = text_of("index.md").split("```mermaid", 1)[1].split("```", 1)[0]
    assert "Interview if needed, then criteria" in chart
    assert "approval if needed" in chart
    assert "```mermaid" not in text_of("flow.md"), (
        "the Overview's chart is the one chart"
    )


def test_the_board_only_shows_and_its_server_merges_only_a_safe_change() -> None:
    board = guide("board.md")
    assert "The board only shows your tasks." in board
    assert "It has no form and no button that answers, starts or merges." in board
    assert "merges each [safe change](merge.md#the-merge-review)" in board


def test_a_moved_base_keeps_the_owners_merge_and_an_approved_task_is_checked_again() -> (
    None
):
    merge = guide("merge.md")
    assert (
        "If the base moves and the merge is yours, your rows and your Inbox question stay, "
        "and no merge agent reads the change again." in merge
    )
    assert (
        "If the merge was the merge agent's, a fresh merge agent reads the change on the "
        "new base." in merge
    )
    assert (
        "Lem always rebases an approved task on a moved base, and runs the checks again "
        "before the merge." in merge
    )
    assert "`Base:" not in merge, "the words between agents stay out of the guide"


def test_squash_body_names_decisions_and_the_pull_request_lists_fixes() -> None:
    merge = guide("merge.md")
    assert "the body of Lem's commit lists the task's decisions" in merge
    assert "the note about a moved base" in merge
    assert "`Lem task: <task>`" in merge
    assert "[Fixed on the way](pull-request.md#what-lem-saw-outside-the-task)" in merge


def test_green_accounts_for_the_owner_and_the_merge_review() -> None:
    pull = guide("pull-request.md")
    assert "You can clear this reason if you approve the revised criteria" in pull
    assert "a change you make through a breaker" in pull
    assert "the lead made a choice that the ladder could not settle" in pull
    for text in (pull, guide("index.md")):
        assert "A call from the merge agent still needs your read." in text
        assert "So does a careful change" not in text


def test_board_waits_go_most_urgent_first_and_in_a_group_oldest_first() -> None:
    guide_text = guide("when-lem-needs-you.md")
    assert (
        "The most urgent thing comes first: breakers and stopped sessions, then questions "
        "and other waits, then plans to read, then merges. In a group, the oldest wait "
        "comes first." in guide_text
    )


def test_home_lists_the_helpers_and_requires_consent_for_jobs() -> None:
    home = guide("index.md")
    for example in (
        "/lem root-cause the import stops at row 5000",
        "/lem ask-expert",
        "/lem panel docs/backlog/export-drops-custom-columns.md",
    ):
        assert example in home
    assert "Lem needs your yes at setup" in home
    assert "`/lem retro`" in home and "`/lem night`" in home


def test_maintainer_rules_cover_command_output_plan_changes_and_time_limits() -> None:
    agents = " ".join((ROOT / "AGENTS.md").read_text(encoding="utf-8").split())
    assert "`lem help` prints text" in agents
    assert "`lem version` prints JSON with no envelope" in agents
    assert "exit 2" in agents
    assert "where later decisions changed it" in agents
    assert "A level that reaches its 30-minute time limit fails" in agents


def part(name: str, heading: str) -> str:
    """The flat text of the part `heading` of the guide `name`, up to the next part of its
    level or above."""
    level = heading.split(" ", 1)[0]
    text = text_of(name).split(f"\n{heading}\n", 1)[1]
    ends = [f"\n{'#' * size} " for size in range(1, len(level) + 1)]
    for end in ends:
        text = text.split(end, 1)[0]
    return " ".join(text.split())


def test_two_computers_has_a_page_that_tells_a_task_on_the_other_mac_before_the_join() -> (
    None
):
    """A task runs on the computer of the session that opened it, and another Mac is a remote
    window of agterm (the owner's ruling, 2026-12-05). The page sits in the board's group, and the
    two parts of a joined computer moved there from the phone's page."""
    nav = [next(iter(entry.items())) for entry in CONFIG["project"]["nav"]]
    assert nav[nav.index(("The board on your phone", "phone.md")) + 1] == (
        "Two computers",
        "two-computers.md",
    )
    sections = CONFIG["project"]["plugins"]["llmstxt"]["sections"]
    assert sections["The board"] == ["board.md", "phone.md", "two-computers.md"]
    page = guide("two-computers.md")
    assert page.startswith(
        "# Two computers A task runs on the computer of the session that opened it. "
        "To work on another Mac, open it as a remote window of agterm."
    )
    task = part("two-computers.md", "## A task on the other computer")
    steps = (
        (
            "The Mac mini has its own agterm, Lem, Plannotator and clone of the repository, as "
            "[Install](install.md) tells. The MacBook connects to it by ssh, with its Tailscale "
            "name `mac-mini`."
        ),
        (
            "On the MacBook, type `agtermctl window remote open mac-mini`. A window of the Mac "
            "mini opens in your agterm."
        ),
        "In a session of that window, type `/lem the footer says Terms`.",
        (
            "The task, its worktree and its checks are on the Mac mini. A question of a "
            "[talk](when-lem-needs-you.md#how-a-task-asks-you) shows in the session of the "
            "task, in that window. Each other question goes to the Inbox of the Mac mini."
        ),
        (
            "The board of the Mac mini shows the task. The board of the MacBook shows it too "
            "after you type `/lem serve join mac-mini` on the MacBook one time."
        ),
    )
    places = [task.index(f"{number}. {step}") for number, step in enumerate(steps, 1)]
    assert places == sorted(places)
    assert (
        page.index("## A task on the other computer")
        < page.index("## Two computers, one address")
        < page.index("### Open a session of the other computer")
    )
    phone = guide("phone.md")
    assert "## Two computers, one address" not in phone
    assert "Open a session of the other computer" not in phone
    for name in NAV:
        assert "phone.md#two-computers-one-address" not in text_of(name), name


def test_the_board_and_the_phone_say_the_plannotator_inbox_sends_the_notifications() -> (
    None
):
    """The owner's ruling of 2026-12-05: the board sends no push to his phone, the Plannotator
    Inbox does."""
    board = guide("board.md")
    phone = guide("phone.md")
    assert (
        "It sends no notifications: the [Plannotator Inbox](phone.md#answer-from-the-inbox) "
        "sends them to your phone." in board
    )
    assert (
        "The board sends no notifications. The [Plannotator Inbox](#answer-from-the-inbox) "
        "sends them to your phone." in phone
    )
    for text in (board, phone):
        assert "web push" not in text.lower()
        assert "push notification" not in text.lower()


def test_go_alone_runs_to_a_pull_request_and_plan_only_stops_with_one_message() -> None:
    """The words as Lem takes them (go-alone-and-the-count-of-waits, 2c74b36df): the merge of a
    task that went alone is his, and its pull request lists the options Lem took; the plan's
    message starts with Build and Drop and the lead's summary, then those options
    (addons/inbox/alone_plan.py), and attaches the plan."""
    away = part("when-lem-needs-you.md", "## When you go away")
    alone = away.split('**"go alone"**', 1)[1].split('**"go alone, plan only"**', 1)[0]
    plan = away.split('**"go alone, plan only"**', 1)[1].split('**"with me"**', 1)[0]
    assert "The task goes on to a pull request." in alone
    assert "The merge is yours, also when the pull request is green." in alone
    assert (
        "The decisions of the pull request list each option that Lem took for you."
        in alone
    )
    assert (
        "the task stops after its plan, with one message in the thread of the task."
        in plan
    )
    assert (
        'The message starts with "Build" and "Drop" and a short summary of the plan.'
        in plan
    )
    assert "Then it gives each option that Lem took for you." in plan
    assert "the message attaches the plan." in plan
    assert 'Answer "Build" or "Drop".' in plan


def test_go_alone_and_busy_take_no_option_of_a_choice_that_an_ended_task_left() -> None:
    """A word on a task that ended is refused as `ended` (`app/owner/heard.py`, `on_task`,
    through `model/decisions/book.py`, `writable`), and the sweep of "busy" passes over an ended
    task (`app/owner/busy_marks.py`, `going`): the page that says "go alone" works at any stage
    names the choice an answered task leaves in the Inbox as an exception."""
    away = part("when-lem-needs-you.md", "## When you go away")
    assert "A task that ended can leave a choice in your Inbox." in away
    assert (
        '"go alone" and "busy" take no option of it, and the choice waits for your pick.'
        in away
    )
