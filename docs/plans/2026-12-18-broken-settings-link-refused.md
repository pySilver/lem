# A broken link to a settings file of the developer's is refused

careful: yes. Two of the owner's topics are in reach: "Lem reads a project's settings wrong: ... a default nobody chose taken for the owner's word", and "The landing lets through a change that should not land: ... one a person should merge". Today a broken link drops the developer's own `branch.land = "owner"`, and the merge agent may merge.

## Acceptance criteria

Size: full, because the change reaches two careful topics: who merges, as the developer's own settings files say it.

1. When a settings file of yours that can say who merges (`.lem/settings.local.toml` or `~/.config/lem/settings.toml`) is a link to a file that no longer exists, `lem settings show` and the merge of your tasks stop, name the broken link and where it points, and ask you to restore that file or remove the link; Lem never uses the project's `.lem/settings.toml` in its place, so the project's choice of who merges is not used for your work.
   1. Anna keeps `.lem/settings.local.toml` as a link to `~/dotfiles/lem/settings.local.toml`, which says `branch.land = "owner"`: she merges her tasks herself. The project's `.lem/settings.toml` says `branch.land = "agent"`: Lem's merge agent merges.
   2. She moves her dotfiles folder, so the link points to nothing.
   3. She runs `lem settings show`.
   4. Lem stops with its message that a settings file cannot be read (code `settings-toml`). The message names the link and the missing file, and says to restore the file or remove the link.
   5. A task of hers that waits for its merge does not merge: the merge reads her files again and stops the same way.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_load.py::test_a_file_that_does_not_read_is_refused_by_name_and_never_read_as_no_file` in `tests/unit/settings/test_load.py`
2. `lem settings show` stops the same way for each of your own settings files: `.lem/settings.local.toml` (your choices for this repository), `~/.config/lem/settings.toml` (your choices for all your repositories) and `~/.config/lem/machine.toml` (the facts about this computer). A link whose file is there keeps working as today.
   - test: `.venv/bin/python -I -B tests --level unit tests/unit/settings/test_load.py::test_a_file_that_does_not_read_is_refused_by_name_and_never_read_as_no_file` in `tests/unit/settings/test_load.py`
3. When you have no settings file of your own, and no link in its place, Lem uses the project's `.lem/settings.toml` as it does today: with no `.lem/settings.local.toml`, no `~/.config/lem/settings.toml`, and `branch.land = "agent"` in the project's file, `lem settings show` gives `agent` from the project's file.
   - no test: the change keeps this behavior; `test_with_no_file_every_value_is_lems_default` and `test_owner_in_any_file_that_may_say_it_wins_over_the_teams_agent[team-agent]` in `tests/unit/settings/test_load.py` hold it.

## Rules and their places

**A developer's own settings file that is a link to a missing target is refused, and is never read as no file.**

The search: `FileNotFoundError`, `is_symlink`, `readlink` and `read_bytes` in `src/lem/settings/`, `src/lem/kernel/stamps.py` and `src/lem/app/init/`, and one layer up, the callers of `files.read` (`reading.source`, `init/legacy.old_tables`, `cli/doctor/old_settings.py`) and of `reading.read` (`settings/load.py`, `settings/landing.py`), and the callers of `load.loaded` that write (`settings/edit.loaded_with`, reached by `settings/write.set_setting` from `lem settings set` and `board/doorway.closed`).

- `src/lem/settings/files.py`, `read`: the one place that reads the machine, home and local files (`reading.source`, and the doctor's two rows below; the team's file goes through `base.team_text` and never reaches it). Task 1 owns it.
- `src/lem/settings/landing.py`, `landing_of`, and `src/lem/app/landing/world.py`, `rules` and `land_now`: the landing and the merge under its lock read the developer's own files through `reading.read`, so the rule of `files.read` reaches them with no change.
- `src/lem/cli/doctor/old_settings.py`, `parked_in` and `start_rows`: they call `files.read` on the home and machine files directly, so a broken link there now refuses; `cli/doctor/rows.guarded` turns that refusal into the part's one row with its why and its fix. No change.
- `src/lem/settings/edit.py`, `loaded_with`: every `lem settings set`, and `lem serve door off` through it (`board/doorway.closed` → `write.set_setting`), loads all four files before it writes, so a broken link to another of the developer's files stops it, as an own file that is not TOML stops it today. No change (the decisions below).
- `src/lem/app/init/legacy.py`, `old_tables`: refuses every link already, before `files.read`. No change.

## Tasks

1. **`files.read` refuses a path that is a link to a missing target.** In `src/lem/settings/files.py`, `read` keeps "none" for a path that is not there and is no link. A `FileNotFoundError` on a path that `is_symlink()` raises `Refusal` with the code `settings-toml` (`TOML`), a `why` that names the file and the missing file at the end of its chain of links (`lem.kernel.files.link_target`, which follows every link of a chain with `os.path.realpath`; `path.readlink()` gives only the first link, which may still be there), and a fix that says to restore the target or remove the link. Its docstring says the new rule. Serves criteria 1, 2 and 3. Files: `src/lem/settings/files.py`, and the test file the tester names. Tests first: a red test of the refusal tells the builder exactly which refusal to make.

## Plan talk

Who argued the plan:

- Reviewer: Codex, seat `codex/gpt-6.3-astra:high` from `.lem/settings.local.toml` (this machine's choice, not a stand-in), status line "GPT 6.3 Astra high". Another family than the defender.
- Defender: Claude Code, status line "Opus 5.5 high".

The say-back agreed with the approved criteria and with the code (`files.read`, `settings/landing.landing_of`, `merge_now.decided`), so there is no question 1. Six turns, five questions, all settled; turns in `talk-turns.md` of the task directory.

2. **A broken home link stops `lem serve door off`.** Settled by a repair (commit 92d10fcf5): a decision accepts the stop, as a home file that is not TOML stops it today, and `edit.loaded_with` joins the places. It held once on the clause "loads all four files"; refuted with `settings/reading.py` `read` (lines 123-124): outside a workspace the load reads the home and the machine file only, and the home file is still read, so the stop holds in or outside a workspace. Settled by the two, not checked by the review.
3. **Task 1 named the first link of a chain, not the missing file.** Settled by a repair (commit 92d10fcf5): task 1 uses `lem.kernel.files.link_target`, which follows the whole chain; the reviewer's simulated chain gave the last file. Reviewer: closed, at the cause. Settled by the two, not checked by the review.
4. **`lem settings set KEY default` on the broken link restores nothing.** Settled by a repair (commit 92d10fcf5): the decision on `set` names the case, one answer with the file read as empty, and no guard, priced there. It held once on the claim that the next merge reads the file again, which does not cover `--machine`; refuted with `settings/places.py` (the `branch` row): `[branch]` is not valid in the machine file, so a merge that does not read it loses no choice of who merges; the merge's own read is of the local and home files (`places.OWN`), as criterion 1 limits it. Settled by the two, not checked by the review.
5. **The places missed the doctor's direct reads.** Settled by a repair (commit 92d10fcf5): `cli/doctor/old_settings.parked_in` and `start_rows` join the places, with `cli/doctor/rows.guarded` turning the refusal into a row. Settled by the two, not checked by the review.
6. **The corrections switch was said to read through the hook's reader.** Settled by a repair (commit 92d10fcf5): it reads through `load.machine_of`, and `says_yes` turns the refusal into "off"; the Jev row of `lem doctor` does use the hook's reader. Settled by the two, not checked by the review.

No repair added a mechanism, no addition was refused, and no question was raised after the first turn.

What changed in the plan: task 1 names the missing file through `lem.kernel.files.link_target` (question 3); "Rules and their places" gains the doctor's two reads and `edit.loaded_with` (questions 2 and 5); "Decisions of the plan" gains the door-off decision and the `default` case of `set` (questions 2 and 4); "What this plan does not verify" names the switch's reader (question 6).

## Decisions of the plan

- **The fix is made where the file is read, `files.read`, so it covers the machine file too.** The ask names the home file and the local file. The same function reads all three files of the developer's, and a broken link to the machine file loses its settings with no word in the same way. One rule in one place is cheaper than a rule for two of three files.
- **A link loop and a link to a file that cannot be read are refused already.** `path.read_bytes()` raises `OSError` (`ELOOP`, `EACCES`), not `FileNotFoundError`, and the branch after it refuses with `settings-toml`. Only the broken link reads as "no file" today.
- **The kept settings of the board (`settings/views_kept.py`) need no change.** Its digest stamps a broken link as the link itself (`kernel/stamps.followed`), not as "no file", and it keeps no refusal: a link that breaks moves the digest, and the next load reads the file and refuses.
- **`lem settings set` on a broken link stays as it is.** It writes the developer's new line at the link's target when the target's folder exists (`edit.written`, `files.write_whole`), which is one way to restore the target, and it refuses a link that ends in no folder. One case restores nothing: `lem settings set KEY default` on the broken link itself. `lines.text_of` reads it as empty text, the edit leaves only Lem's first line, and `edit.written` writes nothing and keeps the link; its answer shows the settings with that file empty (`branch.land` from the project's file, say). That answer is the one place a broken link reads as empty, and it moves nothing: the next `lem settings show`, landing step and merge read the file again through `files.read` and refuse at the link, so no merge takes the project's choice for the developer's. A guard here would prevent one answer that the next command corrects, on an input (taking out a line of a file that is gone) that is rare, so the plan adds none.
- **A broken link to one of the developer's files stops every command that loads the settings whole, `lem serve door off` too.** `board/doorway.closed` writes the machine file through `write.set_setting`, and `edit.loaded_with` loads all four files first, so a broken home link stops it before the door closes. A home file that is not TOML stops it the same way today (`files.decoded` in the same load), so the change adds a third way an own file does not read, not a new kind of stop. The refusal names the link, the missing file and the fix; after it, `door off` runs. No exception for the door: a command that went on past a lost file would act on settings Lem did not read, which is the defect this plan repairs.
- **No documentation task.** No guide says how Lem reads a broken link, so no sentence becomes false, and the refusal names its own fix.

## What this plan does not verify

- A link that a hook reads (the machine file in `hooks/`): out of scope (decision 2). A hook must never fail the developer's session, and it decides only how many test runs wait, never who merges. The Jev row of `lem doctor` (`cli/doctor/jev_row.py`, `collects`) reads the machine file through the hook's own reader too, and a broken link there reads as "off". The corrections switch (`addons/corrections/switch.py`) reads it through `load.machine_of`, which now refuses at a broken link; `says_yes` catches that refusal and answers "off". In both, a broken link reads as "off": no message leaves the machine.
- The board's page for a refused settings load: it shows any refusal of the load the same way, and this change adds no new kind.
