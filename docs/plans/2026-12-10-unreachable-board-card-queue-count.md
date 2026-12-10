# A machine that does not answer, and the queued count, on the workspaces page

careful: no, because no topic of `flow.topics` is reached: the change is what the board shows of its workspaces and of a joined machine; the row record it touches is the board's list of workspaces, no task's record, and it gets a key beside the old ones that an older board reads past.

## Acceptance criteria

Size: full, because two changes reach the workspaces page, the workspace menu of every board page, the sidebar and the row record that two machines exchange.

1. A joined machine whose board does not answer shows one plain line over its workspaces, and its workspaces as dimmed rows with no counts.
   1. silvers-mac-mini is joined, and its board answers 502 Bad Gateway.
   2. Its last answer came 34 hours ago, with the workspace two-mac-trial at /private/tmp/lem-two-mac/two-mac-trial.
   3. The workspaces page shows "silvers-mac-mini does not answer · last answer 34h 00m ago" once, over its rows.
   4. two-mac-trial is a dimmed row: its name on one line, its path on one line, and no counts.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_machine_silent.py::test_criterion_1_one_line_over_the_rows_dimmed_with_no_counts` in `tests/unit/board/pages/test_machine_silent.py`
2. The line of a machine that does not answer holds no text of the HTTP library and no outside link: a 502, a timeout and a refused connection all give "silvers-mac-mini does not answer · last answer 34h 00m ago", never "Server error '502 Bad Gateway' for url …" or a link to developer.mozilla.org.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_machine_silent.py::test_criterion_2_the_line_holds_no_text_of_the_http_library` in `tests/unit/board/pages/test_machine_silent.py`
3. A joined machine that never answered says "silvers-mac-mini has not answered yet", and shows no rows, since Lem knows none of its workspaces.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_machine_silent.py::test_criterion_3_a_machine_that_never_answered_says_so_with_no_rows` in `tests/unit/board/pages/test_machine_silent.py`
4. On the workspaces page, the name and the path of every workspace read on whole lines, never one letter per line, at the phone widths 375, 390 and 430, at a tablet's width of 768 and at a desktop's of 1280, with silvers-mac-mini down as in criterion 1.
   - test: `.venv/bin/python -I -B tests --level browser tests/browser/test_workspaces.py::test_criterion_4_each_name_and_path_takes_whole_lines_with_a_machine_down` in `tests/browser/test_workspaces.py`
5. Each workspace's stats line counts its tasks in the state queued: the lem workspace with 16 waits, 7 building tasks, 2 queued tasks and none in checks and review says "16 wait for you · 7 building · 2 queued · 0 in checks and review"; with no queued task it says "0 queued", as the line says "0" for its other counts.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_queued_count.py::test_criterion_5_the_line_counts_the_queued_tasks_between_building_and_checks` in `tests/unit/board/pages/test_queued_count.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_queued_count.py::test_criterion_5_a_workspace_with_no_queued_task_says_0_queued` in `tests/unit/board/pages/test_queued_count.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_queued_count.py::test_criterion_5_the_open_page_counts_each_queued_task_also_one_under_waits` in `tests/unit/board/pages/test_queued_count.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_queued_count.py::test_criterion_5_the_open_page_with_no_queued_task_says_0_queued` in `tests/unit/board/pages/test_queued_count.py`
6. The workspace menu on every board page shows the stats line of criterion 5 for a workspace that answers, and "silvers-mac-mini does not answer · last answer 34h 00m ago" for a workspace on that machine, never "Not reachable: …".
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_machine_silent.py::test_criterion_6_the_menu_says_the_line_for_a_workspace_of_a_machine_down` in `tests/unit/board/pages/test_machine_silent.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_queued_count.py::test_criterion_5_another_workspace_of_the_menu_counts_its_queued_tasks` in `tests/unit/board/pages/test_queued_count.py`
7. The sidebar counts the queued tasks of its workspace when there are any, and leaves the part out when there are none: "7 build · 2 queued · 1 in checks and review" with 2 queued tasks, "7 build · 1 in checks and review" with none.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_sidebar_queued.py::test_criterion_7_the_sidebar_counts_2_queued_tasks_after_the_building_part` in `tests/unit/board/views/test_sidebar_queued.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/views/test_sidebar_queued.py::test_criterion_7_the_sidebar_leaves_the_queued_part_out_with_none` in `tests/unit/board/views/test_sidebar_queued.py`
8. A joined machine on an older Lem that sends no queued count shows its workspaces with no queued part, never a "0 queued" it did not send, and that machine still reads this machine's rows.
   1. The Mac mini runs Lem 0.4.27, which sends rows with no queued count.
   2. This board shows its workspace lem-scratch with "0 wait for you · 1 building · 0 in checks and review", with no queued part, never a "0 queued" it did not send.
   3. The Mac mini still reads this machine's rows, now with the queued count beside the old counts.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_queued_row_forms.py::test_criterion_8_an_older_lems_row_says_no_queued_part_where_this_lems_says_0` in `tests/unit/board/pages/test_queued_row_forms.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_queued_row_forms.py::test_criterion_8_an_older_lem_reads_this_lems_rows_with_each_old_key` in `tests/unit/board/pages/test_queued_row_forms.py`
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/board/pages/test_queued_row_forms.py::test_criterion_8_the_spaces_header_carries_the_queued_count_beside_the_old_keys` in `tests/unit/board/pages/test_queued_row_forms.py`

## How it works

What the page and the menu show for one joined machine:

```mermaid
flowchart TD
  A["A joined machine"] --> B{"Did it answer the last look?"}
  B -->|"yes"| C["Its rows with their stats line"]
  C --> D{"Does the row carry a queued count?"}
  D -->|"yes"| E["... building · 2 queued · 0 in checks and review"]
  D -->|"no, an older Lem"| F["... building · 0 in checks and review"]
  B -->|"no"| G{"Did it ever answer?"}
  G -->|"yes"| H["One line: HOST does not answer · last answer 34h 00m ago"]
  H --> I["Its last rows, dimmed, name and path only"]
  G -->|"no"| J["One line: HOST has not answered yet, and no rows"]
```

## Tasks

1. **The queued count.** Serves criteria 5, 7 and 8. The row record `Row` (`src/lem/records/workspace.py`) and `Count` (`src/lem/board/counts.py`) get a key `queued: int | None = None` beside the old keys. `count_of` counts the tasks whose status is `queued`; `spaces.current` counts the same for the open page's own row, by status wherever the board stands the task (decision 8), not by the Build column. `spaces.says` puts `· N queued` between the building and the checks part when the row carries a queued count, and leaves the part out when it carries none (an older Lem's row). `rows.gray` drops the queued count with the others. The sidebar's `runs` (`src/lem/board/views/frame/sidebar.py`) adds `N queued` after the building part when N is not zero (decision 10: it shows where the line shows today). The docstrings that quote the old line (`switcher.Space`, `switcher.Box`, `sidebar.says`) take the new one. Tests: unit cases of `says`, `count_of` or `current`, and `runs`; and the two-release case of criterion 8: a row of the old form (JSON with no `queued`) decodes and says no queued part, and a row this code writes decodes with a struct of the old form and keeps each old key. Files: `src/lem/records/workspace.py`, `src/lem/board/counts.py`, `src/lem/board/pages/spaces.py`, `src/lem/board/views/frame/sidebar.py`, `src/lem/addons/peers/rows.py`, `src/lem/board/inputs/switcher.py`, new tests under `tests/unit/board/`.
2. **A machine that does not answer.** Serves criteria 1, 2, 3, 4 and 6. The page groups the rows by machine already; a joined machine that does not answer gets one line over its rows, made from its host and its last answer only, never from `said` (the raw error stays in the record as an old key and in `lem.log`): "HOST does not answer · last answer N ago" with the board's clock wording (decision 2), which the browser's clock moves on as it moves the `answered` part today; or "HOST has not answered yet" when it never answered, with no rows (the empty placeholder row of `Peer.shown` gives the line alone). A machine that answered once with no workspaces gives the first line with no rows (decision 7). Its rows are dimmed, with name and path and no chip. The menu (`spaces.menu`, `switcher.html`) shows the same line as the `says` of each such workspace, and for a machine that never answered one item with no link that says "HOST has not answered yet" (decision 5). The page at `/` keeps the list while a joined machine shows, also one with no rows (decision 6, `src/lem/board/pages/render.py`). The CSS of `.app .workspace` (`skills/lem/assets/board.css`) lets the name and the path keep whole lines at 375, 390, 430, 768 and 1280 px also beside a long stats line, so a chip never squeezes the name column to nothing. Tests: unit cases of the line for a 502, a timeout, a refused connection and a machine that never answered (criteria 2 and 3); a unit case of the menu (criterion 6) and of the redirect; and a browser case of the workspaces index, one of the board's ten main screens, which measures at the five widths that each row's name and path take whole lines (decision 11) with a joined machine down. Files: `src/lem/board/pages/spaces.py`, `src/lem/board/inputs/switcher.py`, `src/lem/board/templates/workspaces.html`, `src/lem/board/templates/switcher.html`, `skills/lem/assets/board.css`, `src/lem/board/pages/render.py`, `src/lem/addons/peers/look.py` when the line needs it, new tests under `tests/unit/board/` and `tests/browser/`.
3. **The documents.** Serves no criterion. `docs/two-computers.md` says that a computer that does not answer shows "Not reachable"; it then shows the line of criteria 1 and 3, and a row's counts include the queued tasks. The docstring of `OLD_AFTER` in `src/lem/board/pages/spaces.py` names `tests/unit/board/pages/test_peer_rows.py`, which no longer exists: it names the case that holds the sum after task 2, or says that none does. Files: `docs/two-computers.md`, `src/lem/board/pages/spaces.py`.

## Decisions

- The examples of criteria 1, 2 and 6 say "34h 00m ago", the board's clock wording (decision 2; the criterion changes 12 to 14).
- The last answer stays in memory: after a restart, a machine that is down says it has not answered yet (decision 3).
- Criterion 6 holds for the pages this machine draws; a page that the other machine draws keeps its own menu until it updates (decision 4).
- The menu's item of a machine that never answered, the redirect, the empty answer, what queued counts, the two check counts, the sidebar's place and the browser measure: decisions 5 to 11 in `lem decisions list unreachable-board-card-queue-count`.

## Not verified

- The page of a real Mac mini on Lem 0.4.27: criterion 8 is held by decoding the two record forms, not by two running machines.
- A page that the other machine draws (decision 4).
