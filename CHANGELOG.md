# Changelog

## Upcoming

## v1.1.0

### 🚀 Enhancement

- The hook now runs on Python 3.11 and 3.12, so `pre-commit` no longer fails to install it under a Python older than 3.13.
  Python 3.11 is the oldest version that has not reached its end of life, and the oldest that the current `pre-commit` runs on.
  The tests run on every supported version. ([#30](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/30))

### 🏠 Internal

- The project is now under the MIT license, which `LICENSE` holds and `pyproject.toml` declares.
  It follows the [REUSE](https://reuse.software) specification, with every file covered by `REUSE.toml` and checked by the [`reuse`](https://pypi.org/project/reuse/) hook.
  The LinkML schema also declares MIT, instead of the CC0 that `gen-python` stamped on `models.py` by default. ([#29](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/29))

## v1.0.0

### 🚀 Enhancement

- The hook now also puts each sentence of reStructuredText files on its own line, with block structure from [`docutils`](https://pypi.org/project/docutils/).
  Files ending in `.rst` or `.rest` are read as reStructuredText. ([#16](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/16))
- Renamed the project from md-lines to sentence-lines, since it is no longer only for Markdown.
  The hook id, the command and the distribution are now `sentence-lines`, and the Python package is `sentence_lines`.
  The `md-lines` hook id still runs the same hook. ([#16](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/16))
- `--diff` now prints the changes instead of making them, as it does in [`ruff`](https://pypi.org/project/ruff/) and [`black`](https://pypi.org/project/black/), and exits 1 when there is something to change.
  It no longer needs `--check` to leave the files alone. ([#24](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/24))
- `--quiet` no longer has the short form `-q`. ([#24](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/24))
- The markup comes from the file name alone.
  Files ending in `.md` or `.markdown` are read as Markdown and files ending in `.rst` or `.rest` as reStructuredText.
  Any other file is reported as an error instead of being read as Markdown. ([#24](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/24))
- An abbreviation given to `--abbreviations` or `--abbreviations-file`, or to `Options`, no longer needs its trailing period, and matches in any letter case. ([#24](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/24))
- `--keep-breaks-after` adds to the characters a line break is kept after, instead of replacing them, so `--keep-breaks-after ';'` is enough to keep breaks after semicolons.
  A break after `.`, `!` or `?` is always kept. ([#24](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/24))
- Every message names the rule it reports by its code, as in `a.md:1: SL002 line holds 2 sentences`.
  A fenced code block that ends early is reported in the same form, as `a.md:3: SL003 code block ends before line 5 ...`.
  `Problem` has a new `code` field. ([#26](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/26))

### 🐛 Bug Fix

- A bracket opened on the previous line no longer keeps the rest of the line from being split. ([#8](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/8))
- Step numbers with a letter, like `4a.`, no longer count as the end of a sentence. ([#9](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/9))
- An ellipsis no longer counts as the end of a sentence. ([#10](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/10))
- A file with a fenced code block that ends early is reported as an error instead of being rewritten.
  The `reflow` function raises `ValueError` for such text. ([#11](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/11))
- A parenthetical at the end of a line, such as `(#1)`, stays with the sentence before it unless it is a sentence itself. ([#20](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/20))
- The error for a fenced code block that ends early also points to a missing `>` marker, which cuts a block in a block quote the same way. ([#21](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/21))

### 📝 Documentation

- Added a documentation site on Read the Docs, with a page for each rule.
  Its examples are produced by the hook when the site is built, and each page links to the tests that cover the rule.
  The tests of fenced code blocks that end early are gathered in one suite. ([#22](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/22))

### 🔩 Dependency Updates

- Regenerated `models.py` with LinkML 1.12.
  The schema test now ignores the LinkML version stamped into it, so a new LinkML release no longer fails the tests. ([#14](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/14))

## v0.1.0

### 🚀 Enhancement

- Initial implementation of the `md-lines` hook, which puts each Markdown sentence on its own line. ([#1](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/1))
