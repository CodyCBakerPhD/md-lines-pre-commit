# Rules

| Rule | Reported as | Fixed by |
| --- | --- | --- |
| [wrapped-sentence](wrapped-sentence.md) | `sentence is wrapped onto line N` | Joining the lines |
| [multiple-sentences](multiple-sentences.md) | `line holds N sentences` | Splitting the line |
| [cut-off-code-block](cut-off-code-block.md) | `code block ends before line N` | Not fixed |

The hook rewrites a file that breaks the first two rules and exits with status 1, as pre-commit expects.
A file that breaks the third is left as it is, and the hook exits with status 2.

## Where the rules apply

Block structure comes from a parser, not from guessing at line prefixes.
Markdown is read with [markdown-it-py](https://github.com/executablebooks/markdown-it-py), a CommonMark parser.
reStructuredText is read with [docutils](https://docutils.sourceforge.io), its reference parser.

The rules apply to the lines of paragraphs only.
That includes paragraphs in list items, block quotes, footnotes, and the bodies of directives such as `.. note::`.

In Markdown, the hook never touches headings, code blocks, tables, HTML blocks and comments, link reference definitions, thematic breaks, or YAML and TOML front matter.

Tests: {test}`test_reflow.py::test_non_prose_blocks_are_untouched`

In reStructuredText, it never touches section titles, literal blocks, comments, tables, line blocks, doctest blocks, substitution definitions, hyperlink targets, figure captions, or the arguments and options of directives.
Directives that docutils does not know, such as Sphinx's `versionadded` or `toctree`, are left alone together with their content.

Tests: {test}`test_reflow_rst.py::test_non_prose_blocks_are_untouched`

```{toctree}
:hidden:

wrapped-sentence
multiple-sentences
cut-off-code-block
```
