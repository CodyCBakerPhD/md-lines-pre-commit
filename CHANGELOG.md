# Changelog

## Upcoming

### 🐛 Bug Fix

- A bracket opened on the previous line no longer keeps the rest of the line from being split. ([#8](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/8))
- Step numbers with a letter, like `4a.`, no longer count as the end of a sentence. ([#9](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/9))
- An ellipsis no longer counts as the end of a sentence. ([#10](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/10))
- A file with a code block that ends early is reported as an error instead of being rewritten. ([#11](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/11))

### 🔩 Dependency Updates

- Regenerated `models.py` with LinkML 1.12.
  The schema test now ignores the LinkML version stamped into it, so a new LinkML release no longer fails the tests. ([#14](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/14))

## v0.1.0

### 🚀 Enhancement

- Initial implementation of the `md-lines` hook, which puts each Markdown sentence on its own line. ([#1](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/1))
