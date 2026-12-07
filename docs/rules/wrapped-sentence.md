# wrapped-sentence (SL001)

{markup}`markdown,rst`

{fix}`yes`

```{code-block} text
:caption: Reported as
:class: rule-message

sentence is wrapped onto line N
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

Tests: {test}`test_reflow.py::test_hard_line_breaks_are_kept`

### A different reStructuredText document

The second line of a reStructuredText paragraph can decide what the paragraph is.
A join that would turn the paragraph into a section title or a list is skipped.

```{example}
:file: example.rst
1. Starts with an enumerator
and continues.
```

Tests: {test}`test_reflow_rst.py::test_reflow_that_would_change_the_structure_is_skipped[join-would-make-a-list]`, {test}`test_reflow_rst.py::test_reflow_that_would_change_the_structure_is_skipped[join-would-make-a-title]`

## Options

`--keep-breaks-after CHARS` keeps a break after any of these characters.
The default is `.!?`.
Add `:;` to keep breaks after colons and semicolons as well.
Sentences are never split there.

```{example} --keep-breaks-after '.!?;'
A clause;
another clause, wrapped
onto a third line.
```

## Tests

- {test}`test_reflow.py::test_wrapped_sentence_is_joined`
- {test}`test_reflow.py::test_existing_break_after_sentence_end_is_kept`
- {test}`test_reflow.py::test_continuation_line_starting_with_link_is_joined`
- {test}`test_reflow.py::test_list_items_keep_sentences_but_join_wrapped_lines`
- {test}`test_reflow.py::test_lazy_continuation_belongs_to_the_list_item`
- {test}`test_reflow.py::test_lazy_block_quote_continuation_gains_marker`
- {test}`test_reflow.py::test_break_after_semicolon_is_joined_by_default_and_kept_when_asked`
- {test}`test_reflow.py::test_problems_report_original_line_numbers`
- {test}`test_reflow_rst.py::test_wrapped_sentence_is_joined_and_sentences_are_split`
