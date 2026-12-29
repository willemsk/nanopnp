# The pictures of nanopnp's design rounds

This branch holds the screenshots of the design rounds of [nanopnp](https://github.com/willemsk/nanopnp)'s
workbench, and nothing else. It shares no commit with `main`, so that a checkout of `main` does not carry them.

- **Where a picture lies:** Each folder is one design topic, such as `frame/` or `molecular/`, and most topics hold
  one folder per round, with the screenshots of that round in its `shots/` folder.
- **What belongs to them:** The texts, verdicts and measures of the same rounds are on `main`, under
  `records/design/`, in folders of the same names.
- **How it changes:** The script `.claude/scripts/gui/rounds.sh` on `main` stores, reads and pushes the pictures.
  Do not commit here by hand.
- **What never happens to it:** It is never merged into another branch, and its history is never rewritten,
  because the pictures of new rounds exist nowhere else.
