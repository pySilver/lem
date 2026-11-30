---
worth: later
where: .lem/settings.toml
added: 2026-11-30
---
# Lem's own settings turn on careful agent after the release that reads it

The owner's ruling of 2026-11-30 (his answer C1) lets the merge agent merge a careful change that
it finds right in a repository whose settings say so, and he said that Lem's own repository says
so. The key is `careful = "agent"` under `[branch]` of `.lem/settings.toml`. The task
`merge-agent-merges-careful-change` added the key to the app, and left the line out of Lem's own
file on purpose: Lem 0.4.3 refuses the whole settings file when `[branch]` holds a key it does not
know ("branch.careful is no key of [branch]", a probe of 2026-11-30), so the line would stop every
`lem` command of this repository on the owner's Mac until the release that reads it is installed.

Until this item is done, a careful task of Lem's own repository still waits for the owner's merge,
with the why "the request is careful: the owner merges it", also when the merge agent finds the
change right.

The fix: the first commit on `main` after the release that reads `branch.careful` adds
`careful = "agent"` under `[branch]` of `.lem/settings.toml`, with a comment over it in the form of
the one `lem init` writes, and removes this item. Its commit message says in plain words that it
changes who merges a careful change in Lem's own repository: from then on, the merge agent merges
a careful change it finds right, and the owner reads it afterwards in "Read what merged". A teammate
who reads only the log then sees the change of who merges, and not only a new line of settings.
