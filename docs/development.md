# Development

```sh
pip install -e ".[dev]"
pytest
pre-commit run --all-files
```

The `dev` extra brings pytest, pre-commit and [LinkML](https://linkml.io).
Conventions for contributors and coding agents are in [AGENTS.md](../AGENTS.md).
The hook checks this repository's own Markdown through `.pre-commit-config.yaml`, at its latest release, the way `pre-commit-hooks` checks itself.

## Layout

- `src/sentence_lines/schema/sentence_lines.yaml` defines the data model (`Options`, `Problem`, `Result`, `Paragraph`) as a LinkML schema.
- `src/sentence_lines/models.py` is generated from the schema and is not edited by hand; the formatters skip it, and a test fails when it and the schema drift apart.
- `src/sentence_lines/globals.py` holds the module-level constants: the abbreviation list, the Markdown and reStructuredText parsers, the regular expressions and `DEFAULT_OPTIONS`.
- `src/sentence_lines/reflow.py` holds the reflow functions only, and `src/sentence_lines/cli.py` the command.
- `src/sentence_lines/rst.py` finds the paragraphs of a reStructuredText document with docutils, and describes its structure so that a reflow can be checked against it.
- `__version__` is read from the installed package metadata, so `pyproject.toml` is the only place the version is written.

After changing the schema, regenerate the model:

```sh
gen-python --no-metadata src/sentence_lines/schema/sentence_lines.yaml > src/sentence_lines/models.py
```

## Repository checks

The pre-commit configuration follows [historia](https://github.com/CodyCBakerPhD/historia): pre-commit-hooks, check-github-workflows, black, ruff (lint plus isort rules, with `--fix`), codespell with the `en-GB_to_en-US` dictionary so the text stays in American English, and this repository's own hook.
pre-commit.ci runs all the hooks on every pull request, this repository's own included.
The Actions workflow runs the tests on the newest Python release and installs the hook from the working tree the way a consumer does, with `pre-commit try-repo`.
The tests job uploads coverage to [Codecov](https://codecov.io/gh/CodyCBakerPhD/md-lines-pre-commit) and fails when the upload does, so the repository needs a `CODECOV_TOKEN` secret (Settings, Secrets and variables, Actions).

## Exit status

`sentence-lines` exits 0 when nothing needed changing, 1 when files were (or in `--check` mode would be) rewritten, and 2 when a file could not be read or one of its fenced code blocks ends early.
