---
worth: no
where: tools/board-kit/build.mjs
added: 2026-12-06
---
# The board kit's build prints an address the bundle would load and does not fail on it

`npm --prefix tools/board-kit run build -- --keep-icons` on 2026-12-06 prints "board-app.js: 290785
bytes; addresses: https://github.com/markedjs/marked., https://turbo.hotwired.dev/handbook/building#working-with-script-elements"
and exits 0. Both addresses are in error texts of marked and Turbo, and the page loads neither. The
build prints each address it finds and fails on none, so a library that would load a file from the
network at run time passes the build, and only a person who reads its output sees the address. The
plan of images-open-in-an-overlay (`docs/plans/2026-12-05-images-open-in-an-overlay.md`, task 1)
asked for this item when the bundle of `main` holds an address.

Decided against: no address of the bundle loads anything today, and a build that fails on one needs a list of allowed addresses kept by hand for each library's error texts.
