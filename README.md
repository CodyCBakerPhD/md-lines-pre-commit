# sentence-lines

A [`pre-commit`](https://pre-commit.com) hook that puts each sentence of a Markdown or reStructuredText file on its own line.

Wrapped sentences are joined back onto one line, and lines that hold several sentences are split, so diffs and reviews work sentence by sentence.

Everything that is not prose stays exactly as it is.

The [documentation](https://sentence-lines-pre-commit.readthedocs.io/en/latest/) has a page for each rule, with examples and links to the tests that cover it.

## Usage

Add the hook to your `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/CodyCBakerPhD/md-lines-pre-commit
    rev: v0.2.0
    hooks:
      - id: sentence-lines
```

The hook runs on Markdown and reStructuredText files.

The project used to be called md-lines.
Its old hook id, `md-lines`, still runs the same hook, so existing configurations keep working until they switch to `sentence-lines`.

Or directly from the command line (after installing with `pip install git+https://github.com/CodyCBakerPhD/md-lines-pre-commit`):

```sh
sentence-lines README.md docs/*.rst        # rewrite in place, exit 1 if anything changed
sentence-lines --check --diff README.md    # only report, with a diff, do not write
```

Files ending in `.rst` or `.rest` are read as reStructuredText and all others as Markdown, unless `--markup` says otherwise.

## What it changes

This hook splits the breaks within paragraphs across lines, primarily sentences but also including list items and block quotes.
Within a paragraph:

- A line that does not end with `.`, `!` or `?` (closing quotes, parentheses or emphasis markers may follow) is joined with the next line, because the sentence was wrapped.
- A line holding several sentences is split at each sentence end, when what follows starts with an uppercase letter, a digit, an opening quote, bracket or emphasis marker, or inline code.
- List items are joined but not split, so an item may hold several sentences on its line; `--split-lists` splits them too, indented to the item's text.
- Block quote markers (`>`) and list indentation are reproduced on the new lines.
- Hard line breaks (two trailing spaces or a trailing backslash) are kept.

What is never touched in Markdown: headings, code blocks and fences, tables, HTML blocks and comments, link reference definitions, thematic breaks, YAML or TOML front matter.
A Markdown file is left alone and reported as an error (exit 2) if one of its fenced code blocks ends early, for example because a line is indented less than the list item that holds the block.
The [cut-off-code-block](https://sentence-lines-pre-commit.readthedocs.io/en/latest/rules/cut-off-code-block.html) rule explains why, and how to fix the file.

Markdown's block structure comes from a CommonMark parser ([`markdown-it-py`](https://pypi.org/project/markdown-it-py/)), not from guessing at line prefixes, so a wrapped line that happens to start with a link or an emphasis marker is still recognized as the continuation of its sentence.

Sentence ends are not detected inside inline code, link destinations, autolinks, inline HTML, bare URLs or `$math$`, nor after common abbreviations (`e.g.`, `etc.`, `Fig.`, `Dr.`, months and so on), initials (`J. Smith`), dotted abbreviations (`U.S.`), an ellipsis (`...`) or an enumerator at the start of a line (`1.`, `4a.` or `#.`).
A bold lead-in such as `**Note.**` stays attached to the sentence it introduces, and no split happens inside unbalanced bold markers, brackets or parentheses.
A parenthetical that ends the line, such as `(#1)` or `([#1](https://example.com/pull/1))`, stays with the sentence before it.
It goes on its own line only when it is a sentence itself, ending in `.`, `!` or `?` like `(See the docs.)`.

## reStructuredText

Block structure comes from [`docutils`](https://pypi.org/project/docutils/), the reference reStructuredText parser.
Paragraphs are reflowed wherever they appear, including list items, block quotes, definitions, field and option lists, footnotes and the bodies of directives such as `.. note::`.
A new line takes the indentation of the body it belongs to.
For example, `:param x: One. Two.` keeps `One.` on the field's line and puts `Two.` on a new line aligned under it.

What is never touched in reStructuredText: section titles, literal blocks, comments, tables (including `list-table` and `csv-table`), line blocks, doctest blocks, substitution definitions, hyperlink targets, figure captions, and the arguments and options of directives.
Directives that [`docutils`](https://pypi.org/project/docutils/) does not know, such as Sphinx's `versionadded` or `toctree`, are left alone together with their content.

Inline literals, interpreted text and hyperlink references are skipped like inline code.
A sentence may also start with a role (`` :func:`f` ``) or a substitution reference (`|name|`).

The second line of a reStructuredText paragraph can decide what the paragraph is, for example when it looks like a title underline or the next item of an enumerated list.
The reflowed document is therefore parsed again, and a paragraph whose reflow would change the structure of the document is left as it is.

## Options

| Option | Default | Meaning |
| --- | --- | --- |
| `--check` | off | Report what would change and exit 1 instead of rewriting files. |
| `--diff` | off | Print a unified diff of the changes. |
| `-q`, `--quiet` | off | Do not list the problems found. |
| `--split-lists` | off | Split sentences inside list items as well. |
| `--keep-breaks-after CHARS` | `.!?` | Keep an existing line break after any of these characters. Add `:;` to keep breaks after colons and semicolons; sentences are never split there. |
| `--abbreviations LIST` | none | Comma-separated words ending in a period that do not end a sentence, added to the built-in list. |
| `--abbreviations-file PATH` | none | File with one such word per line; blank lines and `#` comments are ignored. |
| `--no-default-abbreviations` | off | Start from an empty abbreviation list. |
| `--markup MARKUP` | inferred | Read every file as `markdown` or `rst`. Otherwise `.rst` and `.rest` files are read as reStructuredText and all others as Markdown. Use `rst` for reStructuredText kept in `.txt` files. |

Pass options through `pre-commit` with `args`:

```yaml
      - id: sentence-lines
        args: ["--split-lists", "--abbreviations", "chap.,sect."]
```
