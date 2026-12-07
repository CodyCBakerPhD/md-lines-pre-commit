# multiple-sentences (SL002)

{markup}`markdown,rst`

{fix}`yes`

```{code-block} text
:caption: Reported as
:class: rule-message

SL002 line holds N sentences
```

## What it does

Splits a line that holds more than one sentence, so that each sentence starts a line of its own.
A sentence ends at `.`, `!` or `?` followed by whitespace, when what follows starts a sentence.
A sentence starts with an uppercase letter, a digit, an opening quote, bracket or emphasis marker, or inline code.
In reStructuredText it may also start with a role such as ``:func:`f` `` or a substitution reference such as `|name|`.

A new line keeps the block quote markers of the paragraph.
In a list item or a reStructuredText body, it is indented to the start of the text.

## Why

When a line holds several sentences, a change to one of them marks the whole line as changed.
With one sentence per line, the diff shows the sentence that changed, and a review comment can point at it.

## Example

```{example}
:output:
> This is one sentence. This is another! Is this a third?
```

## Exceptions

### Abbreviations

A period after a common abbreviation does not end a sentence.
The built-in list holds Latin abbreviations such as `e.g.` and `etc.`, cross references such as `Fig.` and `No.`, titles such as `Dr.`, and month names.
To add your own or replace the list, see [Abbreviations](../options.md#abbreviations) on the Options page.

```{example}
Use a parser, e.g. Docutils. See Fig. 2 for the result.
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_abbreviations_initials_and_numbers_do_not_split`
- {test}`test_sl002_multiple_sentences.py::test_custom_abbreviations`

### Initials and dotted abbreviations

A single letter with a period, or several in a row, does not end a sentence.

```{example}
Written by J. Smith in the U.S. Army. It was revised later.
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_abbreviations_initials_and_numbers_do_not_split`
- {test}`test_sl002_multiple_sentences.py::test_dotted_abbreviations_are_detected_without_the_list`

### Ellipses

An ellipsis does not end a sentence.

```{example}
Wait... What happened next? Nobody knows.
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_ellipsis_neither_splits_nor_joins`

### Enumerators

An enumerator at the start of a line, such as `1.`, `4a.` or `#.`, does not end a sentence.

```{example}
4a. Run the tests. Then commit.
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_enumerator_at_line_start_is_not_a_sentence`
- {test}`test_sl002_multiple_sentences.py::test_enumerator_at_line_start_is_not_a_sentence_in_rst`

### Code, links, URLs and math

Punctuation inside inline code, link destinations, autolinks, inline HTML, bare URLs and `$math$` does not end a sentence.

```{example}
Run `make. Then` first. See [the docs](https://example.com/a. B.html) for more.
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_punctuation_inside_inline_constructs_is_ignored`
- {test}`test_sl002_multiple_sentences.py::test_inline_markup_in_rst`

### Bold lead-ins

A bold lead-in such as `**Note.**` stays attached to the sentence it introduces.

```{example}
**Note.** This stays with the label. This does not.
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_bold_label_and_unbalanced_markup_do_not_split`

### Open brackets and emphasis

No split happens while a bracket, a parenthesis or a bold marker is still open.

```{example}
(A remark. Still the same remark.) After it.
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_bold_label_and_unbalanced_markup_do_not_split`
- {test}`test_sl002_multiple_sentences.py::test_bracket_opened_on_the_previous_line_does_not_prevent_splits`

### Trailing parentheticals

A parenthetical at the end of a line stays with the sentence before it, unless it is a sentence itself.

```{example}
Fixed a bug. Added a feature. ([#1](https://example.com/pull/1))
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_trailing_parenthetical_stays_unless_it_is_a_sentence`
- {test}`test_sl002_multiple_sentences.py::test_trailing_parenthetical_reference_stays_in_rst`

### List items

Sentences inside list items stay on the item's line, unless `--split-lists` is given.

```{example}
- First item. Still the first item.
- Second item.
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_list_items_keep_sentences_but_join_wrapped_lines`
- {test}`test_sl002_multiple_sentences.py::test_list_items_keep_sentences_but_join_wrapped_lines_in_rst`

### A different reStructuredText document

A split that would start a new item of an enumerated list in reStructuredText is skipped.

```{example}
:file: example.rst
1. Foo. 2. Bar
more words.
```

Tests:

- {test}`test_sl002_multiple_sentences.py::test_split_that_would_change_the_structure_is_skipped_in_rst[split-would-make-a-second-item]`

## Options

`--split-lists` splits the sentences of list items as well, indented to the item's text.

```{example} --split-lists
- First item. Still the first item.
1. Numbered. Twice.
```

`--abbreviations LIST` adds comma-separated abbreviations that do not end a sentence to the built-in list.
`--abbreviations-file PATH` reads them from a file, one per line, ignoring blank lines and `#` comments.
`--no-default-abbreviations` starts from an empty list.
The trailing period is optional.
See [Abbreviations](../options.md#abbreviations) for more examples.

```{example} --abbreviations chap
See Chap. Three for details. Then continue.
```

## Tests

All of this rule's tests are in [`tests/test_sl002_multiple_sentences.py`](https://github.com/CodyCBakerPhD/sentence-lines-pre-commit/blob/main/tests/test_sl002_multiple_sentences.py).

- {test}`test_sl002_multiple_sentences.py::test_two_sentences_are_split`
- {test}`test_sl002_multiple_sentences.py::test_list_items_keep_sentences_but_join_wrapped_lines`
- {test}`test_sl002_multiple_sentences.py::test_split_lists_option_splits_inside_items_with_matching_indent`
- {test}`test_sl002_multiple_sentences.py::test_nested_list_and_loose_item_paragraph`
- {test}`test_sl002_multiple_sentences.py::test_block_quote_keeps_marker_on_new_lines`
- {test}`test_sl002_multiple_sentences.py::test_list_inside_block_quote`
- {test}`test_sl002_multiple_sentences.py::test_punctuation_inside_inline_constructs_is_ignored`
- {test}`test_sl002_multiple_sentences.py::test_abbreviations_initials_and_numbers_do_not_split`
- {test}`test_sl002_multiple_sentences.py::test_custom_abbreviations`
- {test}`test_sl002_multiple_sentences.py::test_custom_abbreviation_needs_no_period_and_ignores_case`
- {test}`test_sl002_multiple_sentences.py::test_dotted_abbreviations_are_detected_without_the_list`
- {test}`test_sl002_multiple_sentences.py::test_bold_label_and_unbalanced_markup_do_not_split`
- {test}`test_sl002_multiple_sentences.py::test_bracket_opened_on_the_previous_line_does_not_prevent_splits`
- {test}`test_sl002_multiple_sentences.py::test_trailing_parenthetical_stays_unless_it_is_a_sentence`
- {test}`test_sl002_multiple_sentences.py::test_trailing_parenthetical_stays_in_split_list_items`
- {test}`test_sl002_multiple_sentences.py::test_closing_quotes_and_parentheses_after_punctuation`
- {test}`test_sl002_multiple_sentences.py::test_ellipsis_neither_splits_nor_joins`
- {test}`test_sl002_multiple_sentences.py::test_enumerator_at_line_start_is_not_a_sentence`
- {test}`test_sl002_multiple_sentences.py::test_lowercase_after_period_does_not_split`
- {test}`test_sl002_multiple_sentences.py::test_new_lines_stay_in_the_body_of_their_marker_in_rst`
- {test}`test_sl002_multiple_sentences.py::test_list_items_keep_sentences_but_join_wrapped_lines_in_rst`
- {test}`test_sl002_multiple_sentences.py::test_split_lists_option_splits_inside_items_with_matching_indent_in_rst`
- {test}`test_sl002_multiple_sentences.py::test_inline_markup_in_rst`
- {test}`test_sl002_multiple_sentences.py::test_split_sentences_by_markup`
- {test}`test_sl002_multiple_sentences.py::test_enumerator_at_line_start_is_not_a_sentence_in_rst`
- {test}`test_sl002_multiple_sentences.py::test_trailing_parenthetical_reference_stays_in_rst`
- {test}`test_sl002_multiple_sentences.py::test_literal_block_marker_stays_on_the_last_sentence_in_rst`
- {test}`test_sl002_multiple_sentences.py::test_header_paragraph_in_source_order_in_rst`
- {test}`test_sl002_multiple_sentences.py::test_abbreviations_file`
- {test}`test_sl002_multiple_sentences.py::test_no_default_abbreviations`
- {test}`test_sl002_multiple_sentences.py::test_split_that_would_change_the_structure_is_skipped_in_rst`
- {test}`test_sl002_multiple_sentences.py::test_two_sentences_are_split_in_rst`
