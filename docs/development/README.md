# Development

```sh
pip install -e ".[dev]"
pytest
pre-commit run --all-files
```

The `dev` extra brings [`pytest`](https://pypi.org/project/pytest/), `pre-commit` and [LinkML](https://linkml.io).
Conventions for contributors and coding agents are in [AGENTS.md](../../AGENTS.md).
The hook checks this repository's own Markdown through [`.pre-commit-config.yaml`](../../.pre-commit-config.yaml), at its latest release, the way [`pre-commit-hooks`](https://pypi.org/project/pre-commit-hooks/) checks itself.

## Layout

- [`src/sentence_lines/schema/sentence_lines.yaml`](../../src/sentence_lines/schema/sentence_lines.yaml) defines the data model (`Options`, `Problem`, `Result`, `Paragraph`) as a LinkML schema.
- [`src/sentence_lines/models.py`](../../src/sentence_lines/models.py) is generated from the schema and is not edited by hand; the formatters skip it, and a test fails when it and the schema drift apart.
- [`src/sentence_lines/globals.py`](../../src/sentence_lines/globals.py) holds the module-level constants: the abbreviation list, the Markdown and reStructuredText parsers, the regular expressions and `DEFAULT_OPTIONS`.
- [`src/sentence_lines/reflow.py`](../../src/sentence_lines/reflow.py) holds the reflow functions only, and [`src/sentence_lines/cli.py`](../../src/sentence_lines/cli.py) the command.
- [`src/sentence_lines/rst.py`](../../src/sentence_lines/rst.py) finds the paragraphs of a reStructuredText document with [`docutils`](https://pypi.org/project/docutils/), and describes its structure so that a reflow can be checked against it.
- [`docs/`](..) holds the [documentation site](https://sentence-lines-pre-commit.readthedocs.io/en/latest/), and [`docs/_ext/rule_docs.py`](../_ext/rule_docs.py) the Sphinx extension behind its rule pages.
  This page lives in `docs/development/`, which the site leaves out, so it is read here on GitHub.
- [`tests/`](../../tests) has one module per rule, named after its code and name, such as [`test_sl002_multiple_sentences.py`](../../tests/test_sl002_multiple_sentences.py), with the tests for every markup the rule applies to.
  Each rule page in the docs lists the tests of its module.
  [`test_scope.py`](../../tests/test_scope.py) covers where the rules apply, [`test_reflow.py`](../../tests/test_reflow.py) what every reflow does whatever the rule, and [`test_cli.py`](../../tests/test_cli.py) the command.
- `__version__` is read from the installed package metadata, so `pyproject.toml` is the only place the version is written.

After changing the schema, regenerate the model:

```sh
gen-python --no-metadata src/sentence_lines/schema/sentence_lines.yaml > src/sentence_lines/models.py
```

## Documentation

The site is built with [Sphinx](https://www.sphinx-doc.org), the [PyData theme](https://pydata-sphinx-theme.readthedocs.io) and [MyST](https://myst-parser.readthedocs.io) Markdown.
[Read the Docs](https://about.readthedocs.com) builds and hosts it, as configured in [`docs/.readthedocs.yaml`](../.readthedocs.yaml).
It also builds every pull request as a preview, and reports the result as a check on the pull request.

```sh
pip install -e ".[docs]"
sphinx-build --fail-on-warning docs docs/_build/html
```

Each rule has a page under [`docs/rules/`](../rules), with the sections of a [`ruff`](https://pypi.org/project/ruff/) rule page: what it does, why, an example, exceptions, options and tests.
Two helpers from [`docs/_ext/rule_docs.py`](../_ext/rule_docs.py) keep those pages true to the code.
The `example` directive runs `sentence-lines` on its content during the build and shows the file before and after.
The `test` role links to a test on GitHub, as in ``{test}`test_cli.py::test_clean_file_exits_zero` ``, and fails the build when the test does not exist.

## Repository checks

The `pre-commit` configuration follows [historia](https://github.com/CodyCBakerPhD/historia): [`pre-commit-hooks`](https://pypi.org/project/pre-commit-hooks/), `check-github-workflows` and `check-readthedocs`, [`black`](https://pypi.org/project/black/), [`ruff`](https://pypi.org/project/ruff/) (lint plus [`isort`](https://pypi.org/project/isort/) rules, with `--fix`), [`codespell`](https://pypi.org/project/codespell/) with the `en-GB_to_en-US` dictionary so the text stays in American English, [`reuse`](https://pypi.org/project/reuse/) for the copyright and license of every file, and this repository's own hook.
`pre-commit.ci` runs all the hooks on every pull request, this repository's own included.
The Actions workflow runs the tests on the newest Python release and installs the hook from the working tree the way a consumer does, with `pre-commit try-repo`.
The tests job uploads coverage to [Codecov](https://codecov.io/gh/CodyCBakerPhD/md-lines-pre-commit) and fails when the upload does, so the repository needs a `CODECOV_TOKEN` secret (Settings, Secrets and variables, Actions).

## Licensing

The project is under the [MIT license](../../LICENSE) and follows the [REUSE](https://reuse.software) specification.
[`REUSE.toml`](../../REUSE.toml) gives every file the same copyright and license, so a new file needs no header.
A file under another license needs its own annotation there and the text of that license in [`LICENSES/`](../../LICENSES), from `reuse download <SPDX identifier>`.
`LICENSES/MIT.txt` is the standard text that REUSE asks for.
The root `LICENSE` is the same text with the copyright line filled in, for GitHub and the built packages.
The `reuse` hook runs `reuse lint`, which fails when a file is not covered or a license text is missing.

## To do

- Bring back a `--markup` flag that reads every file as one markup, whatever its suffix.
  For now the markup comes from the suffix alone, and any other file is an error.
  The flag would cover files such as plain `.txt` files, for example:

  ```sh
  sentence-lines --markup markdown some_text_file.txt
  ```

  Such files reach the hook through `pre-commit` only with both a `files` pattern and a `types_or` override in the hook's configuration.
  The library already takes the markup as `reflow(..., markup=...)`, so only the command needs the flag.
