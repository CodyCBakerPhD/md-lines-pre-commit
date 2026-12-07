# sentence-lines

A [`pre-commit`](https://pre-commit.com) hook that puts each sentence of a Markdown or reStructuredText file on its own line.

```yaml
repos:
  - repo: https://github.com/CodyCBakerPhD/sentence-lines-pre-commit
    rev: v1.0.0
    hooks:
      - id: sentence-lines
```

See the [documentation](https://sentence-lines-pre-commit.readthedocs.io/en/latest/) for the rules, the options and the command line.
