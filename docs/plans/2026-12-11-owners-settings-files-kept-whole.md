# The owner's settings files kept whole

careful: yes, because the change reaches "Lem writes over something of the developer's: a file in his home or his repository that was there, his settings, his own command or skill of the same name": task 1 changes how Lem writes every file it writes whole, the owner's settings files among them, and task 2 changes what `lem uninstall` removes of his (his two settings files, a marketplace and a plugin named `lem`).

## Acceptance criteria

Size: full, because the change reaches two commands, the one write of a whole file that every record and setting goes through, and a careful topic.

1. A settings file that is a link stays a link when Lem writes a setting into it, and the new line goes into the file the link points at.
   1. `~/.config/lem/settings.toml` is a link to `~/dotfiles/lem/settings.toml`.
   2. The owner sets the reviewer to `codex/gpt-6.2-sol:high` for every repository (`lem settings set seats.reviewer codex/gpt-6.2-sol:high --home`).
   3. `~/.config/lem/settings.toml` is still the link, and `~/dotfiles/lem/settings.toml` holds `reviewer = "codex/gpt-6.2-sol:high"` under `[seats]`, with every other line of it as it was.
   4. The same holds for `~/.config/lem/machine.toml` (`--machine`) and for a repository's `.lem/settings.local.toml` (`--local`).
2. A setting taken back to its default keeps the link, also when no setting is left in the file: after `lem settings set seats.reviewer default --home` takes the last setting out of `~/dotfiles/lem/settings.toml`, `~/.config/lem/settings.toml` is still the link, and `~/dotfiles/lem/settings.toml` holds no setting line.
3. A link whose target's folder is not there gets no write: when `~/dotfiles` is not cloned yet, `lem settings set seats.reviewer codex/gpt-6.2-sol:high --home` refuses, names the link and the file it points at, and says to make that folder or to remove the link; the link stays, and Lem makes no folder and no plain file. When the folder is there and the file is not, Lem makes the file at the target, and the link stays.
4. Each file that Lem rewrites in full keeps its link: when a repository's `.lem/.gitignore` is a link to `shared/lem-gitignore` of the same repository, `lem init` adds its lines to `shared/lem-gitignore`, every other line of that file stays, and the link stays a link.
5. The list that `lem uninstall` shows before its question names each settings file of the owner that is there, and for a file that is a link it says that Lem removes only the link and keeps the file it points at: with `/Users/ania/.config/lem/settings.toml` a link to `/Users/ania/dotfiles/lem/settings.toml` and `/Users/ania/.config/lem/machine.toml` a plain file, the list says that Lem removes `/Users/ania/.config/lem` and `/private/var/folders/q3/x1/T/lem-ask` with the owner's settings file `machine.toml` and the link `settings.toml`, and that `/Users/ania/dotfiles/lem/settings.toml` stays. With neither file there, the line names the two folders alone, as today.
6. `lem uninstall` removes the marketplace `lem`, and the plugin `lem@lem` from it, only when the marketplace's source names Lem's own repository, the `repository` of the plugin manifest that the app ships: a `github` source by its `repo`, or a git address of that repository on GitHub over HTTPS or SSH, with or without `.git`, in any letter case; otherwise the list says that both stay, names their source, and gives the command that removes them.
   1. The app's manifest names `https://github.com/pySilver/lem`.
   2. Ania's Claude Code knows the marketplace `lem` from the source `github`, repository `ania/lem-tools`, and installs `lem@lem` from it in the user scope.
   3. The list before the question says that the plugin `lem@lem` and the marketplace `lem` of the user scope stay, since their source `ania/lem-tools` is not Lem's repository `pySilver/lem`.
   4. After her `yes`, both are still there; the board server, the allow rules and Lem's home folder went.
   5. Bo's Claude Code knows the marketplace `lem` from `https://github.com/pySilver/lem.git`: his plugin and his marketplace go, as today.

## How it works

```mermaid
flowchart TD
  A["Lem writes a whole file"] --> B{"Is the path a link?"}
  B -->|"no"| C["The new file replaces the old one, as today"]
  B -->|"yes"| D{"Is the folder of the link's target there?"}
  D -->|"yes"| E["The new file replaces the target, and the link stays"]
  D -->|"no"| F["Lem refuses, names the link and its target, and writes nothing"]
```

```mermaid
flowchart TD
  A["lem uninstall finds the marketplace lem in a scope"] --> B{"Does its source name the repository of Lem's manifest?"}
  B -->|"yes"| C["The list says it goes, with the plugin lem at lem of that scope"]
  B -->|"no, or the source names no repository"| D["The list says it stays, with the plugin, and names its source"]
```

## Tasks

1. **Every whole write keeps a link** (criteria 1, 2, 3, 4). Tests first: each criterion's case fails on the base, since today the rename replaces the link. `files.write_whole` in `src/lem/kernel/files.py` writes the file a link points at, so the link stays, for every caller at once (the settings edit, `lem init`'s `setup.py`, the uninstall's `rules.py`, which resolves by hand today, and every record). It finds that file with `os.path.realpath(path, strict=os.path.ALLOW_MISSING)`, never `Path.resolve()`: on a link that loops (`settings.toml -> settings.toml`) `Path.resolve()` of Python 3.14.3 gives the link's own path, and the rename would replace the link, while `ALLOW_MISSING` raises `ELOOP` there and still gives the target of a link whose file is not there (both run 2026-12-11 with the worktree's Python). A loop gets the same refusal as a missing folder. When the target's folder is not there, it raises a refusal (`Refusal` of `lem.kernel.errors`, code `link-target`) that names the link and its target, before it writes at the link or its target. `lem init` keeps its boundary (commit 1421ff634: init writes nothing through a link out of the checkout): `ignored` in `setup.py` passes the path of `.lem/.gitignore` through `inside`'s check on the file's own target, so an ignore file that links out of the checkout is refused with `lem-folder` before the write, and one that links into the checkout (criterion 4) is written. `settings/edit.py` `written` never unlinks a link: when only Lem's first line stays, it writes that line through the link; a plain file still goes, as today. `cli/uninstall/rules.py` drops its own `path.resolve()`, which the kernel now does. The personas asked, and the tests check: a comment line of the owner's in the target stays when the last setting goes (criterion 2); a second `lem init` adds no line twice (criterion 4); the refusal names the folder to make as a path the owner can copy (criterion 3). Files: `src/lem/kernel/files.py`, `src/lem/settings/edit.py`, `src/lem/cli/uninstall/rules.py`, `src/lem/app/init/setup.py`; tests `tests/unit/kernel/test_whole_write_links.py` (with a link that loops), `tests/unit/settings/test_settings_links.py`, a case of criterion 4 through `ignored` of `src/lem/app/init/setup.py`, which writes `.lem/.gitignore`, and a case of an ignore file that links out of the checkout, which is refused and written nowhere.
2. **The uninstall names his files and leaves a marketplace that is not Lem's** (criteria 5, 6). Tests first: each case fails on the base. `cli/uninstall/preview.py` names `settings.toml` and `machine.toml` of the home when each exists (a link counts, also one whose target is gone: `Path.is_symlink` or `exists`), a plain file as the owner's settings file, and a link as a link whose target, found as task 1's writer finds it, stays when it is outside the home folder (`shutil.rmtree` unlinks a link inside the folder and does not follow it). A target inside the home folder (`settings.toml -> profiles/personal.toml`) is a file the same `rmtree` removes as a file of the folder, so the list names it as a file of the owner's that goes with the home folder, never as one that stays: criterion 5's case has its target outside the home, and its rule, that the list says what stays, is not made true by the list's words for a file the removal takes. A case with a target inside the home checks that line. A new module of `cli/uninstall/` reads Lem's repository from the `repository` key of `.claude-plugin/plugin.json` under `lem.kernel.paths.root()` (as `cli/version.py` reads its `version`), and says whether a marketplace entry's `source` names it: a `github` source by its `repo`, a `git` or `url` source by a GitHub HTTPS or SSH address of it; owner and name compare with no regard to case, and a trailing `.git` or `/` does not count. A source that names no repository (a `directory`, a `file`, another host) is not Lem's. `cli/uninstall/claude.py` takes a scope's declaration of `lem` only when its source is Lem's; the user scope's marketplace and every install of `lem@lem` only when the entry `lem` of Claude Code's list of known marketplaces (`plugins/known_marketplaces.json`) is Lem's. What stays gets one line in the list, with its source and the line the owner runs to remove it himself. The personas asked for plain words in the list: it says "Lem's own GitHub repository" with its name, never "the manifest"; it says that a plain settings file is deleted; and it says what each folder is (Lem's home folder, Lem's folder of temporary pages). Files: `src/lem/cli/uninstall/claude.py`, `src/lem/cli/uninstall/preview.py`, `src/lem/cli/uninstall/found.py`, a new `src/lem/cli/uninstall/lems_source.py`; tests `tests/unit/cli/test_uninstall_owner_files.py`.
3. **The docs say what the uninstall removes** (no criterion). `docs/update.md`, "Remove", step 3: item 2 says Lem removes the plugin `lem@lem` and the marketplace `lem` only where their source is Lem's repository, and that the list names each that stays; item 4 says the home folder goes with the owner's `settings.toml` and `machine.toml`, which the list names. Build the site once and look at the page at the widths 375, 390, 430, a tablet's and a desktop's (`AGENTS.md`).

## Decisions of the plan

- The fix of the link is in `files.write_whole`, not in the settings edit alone: the defect is one rename that replaces any link, so one fix reaches the settings, `lem init`'s `.lem/.gitignore` and the uninstall's rules file, which resolves by hand today (the owner's rule: fix a class at its source). A record that is a link is written through it too, which is right for every record: nothing of Lem's makes a link.
- Lem's repository comes from the manifest the app ships, never a name fixed in the code: a fork changes its manifest's `repository`, and then the fork's own marketplace is Lem's for its uninstall.
- No lock is added. The candidate commit efdbb8b1 (tag `archive/portable-lem`) adds a lock on the target's folder; the failure it prevents needs two settings files that link to one target and two writes at one moment, an input no setup of Lem makes. Refused, unpriced.
- The owner's two settings files go with the home folder, as today, and the list names them (the ask's fix). The candidate keeps them, and keeps a home that is a link; that goes past the ask and is left out.
- An install of `lem@lem` whose marketplace is not Lem's stays too (criterion 6): the plugin `lem@lem` comes from the marketplace `lem`, so a foreign marketplace makes it the owner's own plugin of the same name, the same topic as the marketplace.

## Not verified

- A home folder `~/.config/lem` that is itself a link: `shutil.rmtree` refuses a link, so the uninstall ends with a fault today and removes nothing. It loses no file; task 2's builder files it as an outside defect when it holds.
- Claude Code's own write of `known_marketplaces.json` after `claude plugin marketplace remove`: the tests use a fake `claude`.
