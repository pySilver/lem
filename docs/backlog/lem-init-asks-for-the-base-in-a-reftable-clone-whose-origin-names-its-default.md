---
worth: no
where: src/lem/app/init/origin.py:default_branch
added: 2026-12-11
---
# Lem init asks for the base in a reftable clone whose origin names its default

In a clone whose refs git keeps in a reftable (`git clone --ref-format=reftable URL`),
`git symbolic-ref refs/remotes/origin/HEAD` names `refs/remotes/origin/main`, but `lem init` with
no `--base` refuses with `no-base`, "origin names no default branch", and asks the owner for
`--base`. `default_branch` in `src/lem/app/init/origin.py` reads the file
`.git/refs/remotes/origin/HEAD`, which a reftable repository does not have, while the reader of
the team's file asks git (`GitRefs.origin_default`) and finds `main`.

Seen by the builders of task team-settings-read-from-the-base-or-refused, and filed by its polish
pass (2026-12-11).

Decided against: the refusal names its fix, `lem init --base BRANCH`, and a reftable clone is rare.
