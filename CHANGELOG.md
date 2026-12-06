# Changelog

## Upcoming

### 🚀 Enhancement

- The hook now also puts each sentence of reStructuredText files on its own line, with block structure from docutils.
  Files ending in `.rst` or `.rest` are read as reStructuredText, and `--markup` chooses explicitly. ([#16](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/16))

### 🔩 Dependency Updates

- Regenerated `models.py` with LinkML 1.12.
  The schema test now ignores the LinkML version stamped into it, so a new LinkML release no longer fails the tests. ([#14](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/14))

## v0.1.0

### 🚀 Enhancement

- Initial implementation of the `md-lines` hook, which puts each Markdown sentence on its own line. ([#1](https://github.com/CodyCBakerPhD/md-lines-pre-commit/pull/1))
