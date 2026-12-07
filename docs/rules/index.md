# Rules

```{toctree}
:hidden:

wrapped-sentence
multiple-sentences
cut-off-code-block
```

| Code | Rule | Markup | Fix | Reported as | Exit code |
| --- | --- | --- | --- | --- | --- |
| SL001 | [wrapped-sentence](wrapped-sentence.md) | {markup}`markdown,rst` | {fix}`yes` | `sentence is wrapped onto line N` | 1 |
| SL002 | [multiple-sentences](multiple-sentences.md) | {markup}`markdown,rst` | {fix}`yes` | `line holds N sentences` | 1 |
| SL003 | [cut-off-code-block](cut-off-code-block.md) | {markup}`markdown` | {fix}`no` | `code block ends before line N` | 2 |

## Where the rules apply

Block structure comes from a parser, not from guessing at line prefixes.
Markdown is read with [`markdown-it-py`](https://pypi.org/project/markdown-it-py/), a CommonMark parser.
reStructuredText is read with [`docutils`](https://pypi.org/project/docutils/), its reference parser.

The rules apply to the lines of paragraphs only.
That includes paragraphs in list items, block quotes, footnotes, and the bodies of directives such as `.. note::`.

In Markdown, the hook never touches headings, code blocks, tables, HTML blocks and comments, link reference definitions, thematic breaks, or YAML and TOML front matter.

In reStructuredText, it never touches section titles, literal blocks, comments, tables, line blocks, doctest blocks, substitution definitions, hyperlink targets, figure captions, or the arguments and options of directives.
Directives that [`docutils`](https://pypi.org/project/docutils/) does not know, such as Sphinx's `versionadded` or `toctree`, are left alone together with their content.
