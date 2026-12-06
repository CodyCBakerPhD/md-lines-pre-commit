# Options

| Option | Default | Meaning |
| --- | --- | --- |
| `--check` | off | Report what would change and exit 1 instead of rewriting files. |
| `--diff` | off | Print a unified diff of the changes. |
| `--markup MARKUP` | by file name | Read every file as `markdown` or `rst`. |
| `--split-lists` | off | Split sentences inside list items as well. See [multiple-sentences](rules/multiple-sentences.md#options). |
| `--keep-breaks-after CHARS` | `.!?` | Keep an existing line break after any of these characters. See [wrapped-sentence](rules/wrapped-sentence.md#options). |
| `--abbreviations LIST` | none | Comma-separated words ending in a period that do not end a sentence, added to the built-in list. |
| `--abbreviations-file PATH` | none | File with one such word per line. Blank lines and `#` comments are ignored. |
| `--no-default-abbreviations` | off | Start from an empty abbreviation list. |
| `-q`, `--quiet` | off | Do not list the problems found. |

Pass options through pre-commit with `args`:

```yaml
      - id: sentence-lines
        args: ["--split-lists", "--abbreviations", "chap.,sect."]
```

## Exit status

| Status | Meaning |
| --- | --- |
| 0 | Nothing needed changing. |
| 1 | Files were rewritten, or would be with `--check`. |
| 2 | A file could not be read, or one of its fenced code blocks ends early. See [cut-off-code-block](rules/cut-off-code-block.md). |

Tests: {test}`test_cli.py::test_clean_file_exits_zero`, {test}`test_cli.py::test_rewrites_and_exits_one`, {test}`test_cli.py::test_check_mode_does_not_write`, {test}`test_cli.py::test_missing_file_exits_two`
