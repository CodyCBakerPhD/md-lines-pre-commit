# Options

| Option | Default | Meaning |
| --- | --- | --- |
| `--check` | off | Report what would change and exit 1 instead of rewriting files. |
| `--diff` | off | Print a unified diff of the changes and exit 1 instead of rewriting files. |
| `--quiet` | off | Do not list the problems found. |
| `--split-lists` | off | Split sentences inside list items as well.<br><br>See [multiple-sentences](rules/multiple-sentences.md#options). |
| `--keep-breaks-after CHARS` | none | Also keep an existing line break after any of these characters, as always after `.`, `!` and `?`.<br><br>See [wrapped-sentence](rules/wrapped-sentence.md#options). |
| `--abbreviations LIST` | none | Comma-separated abbreviations that do not end a sentence, added to the built-in list. The trailing period is optional.<br><br>See [Abbreviations](#abbreviations). |
| `--abbreviations-file PATH` | none | File with one such abbreviation per line. Blank lines and `#` comments are ignored.<br><br>See [Abbreviations](#abbreviations). |
| `--no-default-abbreviations` | off | Start from an empty abbreviation list.<br><br>See [Abbreviations](#abbreviations). |

Pass options through `pre-commit` with `args`:

```yaml
      - id: sentence-lines
        args: ["--split-lists", "--abbreviations", "chap,sect"]
```

## Abbreviations

A period after a known abbreviation does not end a sentence.
The built-in list covers Latin abbreviations such as `e.g.` and `etc.`, cross references such as `Fig.` and `No.`, titles such as `Dr.`, and month names.
Initials such as `J.` and dotted abbreviations such as `U.S.` never end a sentence, with or without a list.

The three options below add to the list or replace it, and they combine.
An abbreviation matches in any letter case, and its trailing period is optional.

### Add a few with `--abbreviations`

```{example} --abbreviations chap,sect
See Chap. Three and Sect. Two for details. Then continue.
```

### Add many with `--abbreviations-file`

Put one abbreviation per line in a file.
Blank lines and `#` comments are ignored.

```text
# Abbreviations used in this project's docs.
chap
sect
thm.
```

Then point the hook at it.
`pre-commit` runs hooks from the root of the repository, so the path is relative to it.

```yaml
      - id: sentence-lines
        args: ["--abbreviations-file", "docs/abbreviations.txt"]
```

### Replace the built-in list with `--no-default-abbreviations`

Only your own abbreviations count then.
Here `etc.` ends a sentence, while `Chap.` still does not.

```{example} --no-default-abbreviations --abbreviations chap
See Chap. Three, the appendix, etc. Then continue.
```

## Exit status

| Status | Meaning |
| --- | --- |
| 0 | Nothing needed changing. |
| 1 | Files were rewritten, or would be with `--check`. |
| 2 | A file could not be read, its name does not end in a supported suffix, or one of its fenced code blocks ends early.<br><br>See [cut-off-code-block](rules/cut-off-code-block.md). |
