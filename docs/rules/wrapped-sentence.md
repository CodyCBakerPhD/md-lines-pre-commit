# wrapped-sentence (SL001)

{markup}`markdown,rst`

{fix}`yes`

```{code-block} text
:caption: Reported as
:class: rule-message

SL001 sentence is wrapped onto line N
```

## What it does

Joins a line with the next one when it does not end a sentence.
A line ends a sentence when its last character is `.`, `!` or `?`, which closing quotes, brackets or emphasis markers may follow.
Wrapped lines of list items and block quotes are joined too, without their markers and indentation.

## Why

A sentence wrapped at a fixed width is wrapped again whenever a word in it changes.
A one-word edit then shows up as a change to several lines.
With the sentence on one line, the diff shows the sentence that changed and nothing else.

## Example

```{example}
:output:
A sentence that was wrapped
at a fixed width, as editors do.
```

## Exceptions

### Hard line breaks

A line that ends with a backslash or two spaces keeps its break.

```{example}
Roses are red,\
violets are blue,
and this line is joined.
```

Tests:

- {test}`test_sl001_wrapped_sentence.py::test_hard_line_breaks_are_kept`

### A different reStructuredText document

The second line of a reStructuredText paragraph can decide what the paragraph is.
A join that would turn the paragraph into a section title or a list is skipped.

```{example}
:file: example.rst
1. Starts with an enumerator
and continues.
```

Tests:

- {test}`test_sl001_wrapped_sentence.py::test_join_that_would_change_the_structure_is_skipped_in_rst[join-would-make-a-list]`
- {test}`test_sl001_wrapped_sentence.py::test_join_that_would_change_the_structure_is_skipped_in_rst[join-would-make-a-title]`

## Options

`--keep-breaks-after CHARS` also keeps a break after any of these characters.
A break after `.`, `!` or `?` is always kept.
Sentences are never split after the characters given here.

```{example} --keep-breaks-after ';'
A clause;
another clause, wrapped
onto a third line.
```

## Tests

All of this rule's tests are in [`tests/test_sl001_wrapped_sentence.py`](https://github.com/CodyCBakerPhD/sentence-lines-pre-commit/blob/main/tests/test_sl001_wrapped_sentence.py).

- {test}`test_sl001_wrapped_sentence.py::test_wrapped_sentence_is_joined`
- {test}`test_sl001_wrapped_sentence.py::test_existing_break_after_sentence_end_is_kept`
- {test}`test_sl001_wrapped_sentence.py::test_break_after_semicolon_is_joined_by_default_and_kept_when_asked`
- {test}`test_sl001_wrapped_sentence.py::test_break_after_a_sentence_end_is_kept_whatever_else_is_asked`
- {test}`test_sl001_wrapped_sentence.py::test_hard_line_breaks_are_kept`
- {test}`test_sl001_wrapped_sentence.py::test_continuation_line_starting_with_link_is_joined`
- {test}`test_sl001_wrapped_sentence.py::test_lazy_block_quote_continuation_gains_marker`
- {test}`test_sl001_wrapped_sentence.py::test_lazy_continuation_belongs_to_the_list_item`
- {test}`test_sl001_wrapped_sentence.py::test_line_starting_with_greater_than_is_text_in_rst`
- {test}`test_sl001_wrapped_sentence.py::test_join_that_would_change_the_structure_is_skipped_in_rst`
- {test}`test_sl001_wrapped_sentence.py::test_wrapped_sentence_is_joined_in_rst`
