# sentence-lines

```{toctree}
:hidden:

rules/index
options
```

A [`pre-commit`](https://pre-commit.com) hook that puts each sentence of a Markdown (`.md`/`.markdown`) or reStructuredText (`.rst`/`.rest`) file on its own line.

- Wrapped sentences are joined back onto one line.
- Lines that hold several sentences are split.
- Everything that is not prose stays exactly as it is.

Diffs and reviews then work sentence by sentence.

```{example}
The quick brown fox jumps over the lazy dog. The dog, unimpressed, rolls
over and goes back to sleep. The fox moves on.
```

Add the hook to your `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/CodyCBakerPhD/sentence-lines-pre-commit
    rev: v1.0.0
    hooks:
      - id: sentence-lines
```

Or run it from the command line, after `pip install git+https://github.com/CodyCBakerPhD/sentence-lines-pre-commit`:

```sh
sentence-lines README.md docs/*.rst  # rewrite in place, exit 1 if anything changed
sentence-lines --diff README.md      # print what would change, do not write
```
