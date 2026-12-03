---
worth: no
where: src/lem/model/landing/merge_asked.py:github_refusal
added: 2026-12-03
---
# A merge agent's merge typed by hand after GitHub's conflict refusal names the owner's word

Task `gift-note` is `open` with tip `1111111`. The server's merge of `1111111` by the merge agent
is refused by GitHub: "Pull Request has merge conflicts", kept from `github`, of kind `base`,
`by: merger`. `lem land next gift-note` names `start`, a new round onto the base. A person who
types `lem land merge gift-note --by merger` by hand for that tip gets the refusal of
`merge_asked.github_refusal`, whose fix says "the owner acts on GitHub, then merges it on his
word", though the step that is due is the new round, `lem land start gift-note`.

Decided against: only the server runs a merge by the merge agent, so only a command typed by hand meets it.
