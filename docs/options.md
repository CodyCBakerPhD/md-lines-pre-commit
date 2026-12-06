# Options

| Option | Default | Meaning |
| --- | --- | --- |
| `--check` | off | Report what would change and exit 1 instead of rewriting files. |
| `--diff` | off | Print a unified diff of the changes and exit 1 instead of rewriting files. |
| `--quiet` | off | Do not list the problems found. |
| `--split-lists` | off | Split sentences inside list items as well.<br><br>See [multiple-sentences](rules/multiple-sentences.md#options). |
| `--keep-breaks-after CHARS` | `.!?` | Keep an existing line break after any of these characters.<br><br>See [wrapped-sentence](rules/wrapped-sentence.md#options). |
| `--abbreviations LIST` | none | Comma-separated words ending in a period that do not end a sentence, added to the built-in list. |
| `--abbreviations-file PATH` | none | File with one such word per line. Blank lines and `#` comments are ignored. |
| `--no-default-abbreviations` | off | Start from an empty abbreviation list. |
| `--markup MARKUP` | inferred | Read every file as `markdown` or `rst`. Otherwise `.rst` and `.rest` files are read as reStructuredText and all others as Markdown. Use `rst` for reStructuredText kept in `.txt` files. |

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
| 2 | A file could not be read, or one of its fenced code blocks ends early.<br><br>See [cut-off-code-block](rules/cut-off-code-block.md). |
