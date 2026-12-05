# The Plannotator cards leave Lem, and `lem doctor` stops asking for the Plannotator Board

careful: no, because the change removes code that nothing calls (the cards of the Plannotator port, the Inbox's `capabilities` call) and one row of `lem doctor`; it writes no record, merges nothing, changes no check of a landing and no hook, and it follows the ruling "Lem's board is the monitor" (`docs/rulings/rulings.md`, "The board and the pages for him") instead of reopening one.

## Acceptance criteria

Size: full, because the removal reaches the Plannotator port, its adapter, the Inbox's capability call, two lem doctor files that keep their other rows, the test stand-in and one docs page.

1. Lem has no code that makes or reads a card on the Plannotator Board: `src/lem/ports/plannotator_cards.py` and `src/lem/adapters/plannotator_cards.py` are gone, `src/lem/ports/plannotator.py` has no card methods, the Inbox has no `capabilities` call and no records for it, and the Plannotator stand-in under `tests/fakes` has no card methods either.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/plannotator/test_no_cards.py` in `tests/unit/plannotator/test_no_cards.py`
2. `lem doctor` prints no row that asks for the Plannotator Board, and its other Plannotator rows stay as they are: on a Mac with the Board off, `lem doctor` prints the rows of the `plannotator` program, the Inbox, its tailnet address, the plugin and the `plannotator-visual-explainer` skill as before, and no row named "Plannotator Board".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/doctor/test_plannotator.py` in `tests/unit/settings/doctor/test_plannotator.py`
3. No page of `docs/` says that Lem uses the Plannotator Board: the line of `docs/install.md` that names "Plannotator Board, the cards of work in the Inbox" is gone.
   - no test: the change removes two sentences of a document; the guides' unit cases build the changed page.

## Tasks

1. **The card code and the Board row leave** (criteria 1 and 2).
   - Remove `src/lem/ports/plannotator_cards.py` and `src/lem/adapters/plannotator_cards.py`.
   - `src/lem/ports/plannotator.py`: the `Board` protocol and the import of the card records go; `Plannotator` takes `Inbox` in its place; `Inbox` loses `capabilities` and the word "its switches" in its docstring; the module docstring stops naming the card and `plannotator_cards`.
   - `src/lem/ports/plannotator_inbox.py`: `Switch`, `Switches` and `Capabilities` go, and the docstring stops naming `plannotator inbox capability`.
   - `src/lem/adapters/plannotator_inbox.py`: `InboxCalls.capabilities` goes, and the docstring stops naming `inbox capability` and `card`. `src/lem/adapters/plannotator.py`: `PlannotatorCli` takes `InboxCalls` in place of `CardCalls`, and its docstring stops naming the cards. `src/lem/adapters/plannotator_run.py`: the `board_off` entry of `FIXES` goes (only `card` commands give that code), and the comments and docstrings that name `card` stop naming it; `FIXES` stays as an empty table only when something still reads it, else it goes with its use and every refusal takes `OTHER_FIX`.
   - `src/lem/cli/doctor/plannotator_rows.py`: `board_row`, `NOT_RUNNING` and `NOT_READ` (when nothing else reads them) go, and `plannotator_rows` returns the program, the Inbox, the tailnet address and the plugin, also when no program is installed; the docstrings stop naming the Board. `src/lem/cli/doctor/plannotator_words.py`: `BOARD` goes, and the module docstring stops saying that the Board is required and that a fix names "Capabilities for the Board". The words of `PROGRAM` stay as they are (decision 2). `src/lem/cli/doctor/tool_words.py`: the docstring sentence "required with its Inbox and its Board" stops naming the Board.
   - Tests: `tests/fakes/plannotator.py` loses `board_on`, `board`, `carded`, `create`, `move`, `say`, `cards` and `capabilities`, and its docstring the cards. `tests/contract/test_fakes.py` (the stopped Inbox's `reached`, lines 92-99) reads the messages alone. `tests/contract/test_plannotator.py` stops importing `CARD`, and it and `tests/contract/suites/plannotator.py` and `tests/contract/test_ask_page.py` lose the card case and the card and capability calls. In `tests/unit/plannotator/`, the card and capability cases go from `test_fake.py`, `test_inbox.py` and `test_records.py`, and the `card` key from `stand_in.py`. `tests/unit/settings/doctor/test_plannotator.py` and `stage.py` lose the Board row's cases and the stand-in's answer to `inbox capability`.
   - New test of criterion 1, `tests/unit/plannotator/test_no_cards.py`: neither module `lem.ports.plannotator_cards` nor `lem.adapters.plannotator_cards` can be found (`importlib.util.find_spec`); `Plannotator`, `Inbox`, `PlannotatorCli` and `FakePlannotator` have none of `create`, `move`, `say`, `cards`, `capabilities`; `lem.ports.plannotator_inbox` has no `Capabilities`, `Switches` or `Switch`. It fails on the base commit, where each exists.
   - New test of criterion 2, in `tests/unit/settings/doctor/test_plannotator.py`: with the Inbox running and its Board off, the rows are those of the program, the Inbox, the tailnet address and the plugin, in that order, no row is named "Plannotator Board", the stand-in is never asked `inbox capability`, and the rows that stay have the same names, needs and texts as the words of `plannotator_words.py`; the same with no `plannotator` on the PATH. The explainer row comes from `src/lem/cli/doctor/explainer.py` and does not change. It fails on the base commit, which prints the Board row.
   - Files: those named.
2. **The install page** (criterion 3). `docs/install.md`: the bullet "Plannotator Board, the cards of work in the Inbox" (line 37) goes, and the sentence "Turn the Board on in the Inbox, in Settings, Capabilities." (line 51) goes (decision 3). No other page of `docs/` names the Plannotator Board (`grep -rn -i "plannotator board\|board on\|capabilit" docs/*.md` on 2026-12-05 found those two lines, and in `docs/board.md` and `docs/free-hour.md` only Lem's own board and the word "capability"). Files: `docs/install.md`.

## Decisions of the plan

- Decision 1 (by Lem, in the shape): only the Board row leaves `plannotator_rows.py` and `plannotator_words.py`; both files stay with their other rows.
- Decision 2 (by the gate): the words of the `plannotator` program row ("the Plannotator Inbox and its Board") stay as they are, because criterion 2 says the other rows print "as before", and the owner approved it after his page named this gap.
- Decision 3 (by the lead): the sentence of `docs/install.md` that tells the owner to turn the Board on goes with line 37, because criterion 3's rule is that no page says Lem uses the Board.
- `skills/lem/stages/init.md` (lines 27-38) stops the onboarding on a required row that fails. With the Board row gone, a Mac with the Board off passes that step: that is the change the ruling asks for, and the stage's text names no Board, so it does not change.

## What it will not verify

- A run of `lem doctor` against the owner's real Plannotator: the unit cases run the rows against the stand-in program of `tests/unit/settings/doctor/stage.py`.
