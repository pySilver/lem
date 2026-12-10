---
worth: no
where: src/lem/hooks/git_files.py:blobs
added: 2026-12-10
---
# The hook reads a lost blob of the base's team file as no file

In a repository whose main checkout is on a branch `other` while the base is `main`, and whose
blob of `main:.lem/settings.toml` is gone from `.git/objects`, `git cat-file --batch` answers
`<id> missing` for that name. `blobs` in `src/lem/hooks/git_files.py` reads that line as "no
file", so `lem.hooks.team_file.team_text` gives the working file (`[branch] base = 'main'` with
the line `# working`), while `lem.settings.base.team_text` raises `Unanswered` ("git cat-file
refs/heads/main:.lem/settings.toml: bad file"). The load fence then reads `checks.tests` from the
working file of a damaged repository.

Seen by the polish pass of task suite-settings-source (2026-12-10), whose fix of `show` made the
app refuse there.

Decided against: only a repository with a lost object meets it, and there every command of the app refuses
