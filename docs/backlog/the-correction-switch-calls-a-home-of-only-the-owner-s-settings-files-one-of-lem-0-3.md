---
worth: no
where: src/lem/addons/corrections/switch.py:collects
added: 2026-12-11
---
# The correction switch calls a home of only the owner's settings files one of Lem 0.3

On a new Mac the owner's dotfiles leave `~/.config/lem` holding only `machine.toml`, with
`collect = true` under `[corrections]`. `lem settings set` and the board take such a home as an
empty home of this Lem (`folders.home_marked` counts `settings.toml` and `machine.toml` as files of
an empty home), but `collects` calls `folders.form(home, frozenset())`, which calls that home a
folder of Lem 0.3. So `says_yes` answers no, and the machine collects no correction until the first
write of Lem (the board's start, a `lem settings set`) marks the home.

Decided against: the first write of Lem marks the home, so the window ends at once, and on the base such a home collected nothing either.
