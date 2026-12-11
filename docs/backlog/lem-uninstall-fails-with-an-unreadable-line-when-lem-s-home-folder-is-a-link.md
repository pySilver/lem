---
worth: later
where: src/lem/cli/uninstall/computer.py:removed
added: 2026-12-11
---
# lem uninstall fails with an unreadable line when Lem's home folder is a link

The owner keeps his Lem home in his dotfiles: `~/.config/lem` is a link to `~/dotfiles/lem`. He
runs `lem uninstall` and types `yes`. Lem stops the board server, removes the plugin, takes its
allow rules out and cleans each repository. Then `removed` calls `shutil.rmtree` on the link, which
raises `OSError("Cannot call rmtree on a symbolic link")`; Python 3.14.3 prints it as
`OSError: [Errno None] None: '/Users/ania/.config/lem'`. The step fails with that line, which says
neither that the folder is a link nor what to do, and each later run of `lem uninstall` fails the
same step again.
