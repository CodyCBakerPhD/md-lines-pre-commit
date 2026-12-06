# sentence-lines

A [pre-commit](https://pre-commit.com) hook that puts each sentence of a Markdown (`.md`) or reStructuredText (`.rst`/`.rest`) file on its own line.

- Wrapped sentences are joined back onto one line.
- Lines that hold several sentences are split.
- Everything that is not prose stays exactly as it is.

Diffs and reviews then work sentence by sentence.

```{example}
The quick brown fox jumps over the lazy dog. The dog, unimpressed, rolls
over and goes back to sleep. The fox moves on.
```

## Usage

Add the hook to your `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/CodyCBakerPhD/sentence-lines-pre-commit
    rev: v0.2.0
    hooks:
      - id: sentence-lines
```

It runs on Markdown and reStructuredText files.
Files ending in `.rst` or `.rest` are read as reStructuredText and all others as Markdown.

## Rules

| Rule | Reported as | Fixed by |
| --- | --- | --- |
| [wrapped-sentence](rules/wrapped-sentence.md) | `sentence is wrapped onto line N` | Joining the lines |
| [multiple-sentences](rules/multiple-sentences.md) | `line holds N sentences` | Splitting the line |
| [cut-off-code-block](rules/cut-off-code-block.md) | `code block ends before line N` | Not fixed |

See [Rules](rules/index.md) for where they apply, and [Options](options.md) for how to adjust them.

```{toctree}
:hidden:

rules/index
options
development
changelog
```
