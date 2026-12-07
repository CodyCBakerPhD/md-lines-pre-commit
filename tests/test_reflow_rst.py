import pytest

from sentence_lines import DEFAULT_ABBREVIATIONS, Options, reflow, split_sentences

pytestmark = pytest.mark.ai_generated


def fix(text, **kwargs):
    settings = {"abbreviations": sorted(DEFAULT_ABBREVIATIONS), **kwargs}
    return reflow(text=text, options=Options(**settings), markup="rst").text


def test_wrapped_sentence_is_joined_and_sentences_are_split():
    text = "First one. Second\none wrapped.\n"
    assert fix(text) == "First one.\nSecond one wrapped.\n"
    assert fix(fix(text)) == fix(text)


def test_problems_report_original_line_numbers():
    result = reflow(text="Title\n=====\n\nOne\nwrapped. Two.\n", markup="rst")
    assert [(p.line, p.code, p.message) for p in result.problems] == [
        (4, "SL001", "sentence is wrapped onto line 5"),
        (4, "SL002", "line holds 2 sentences"),
    ]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(":param x: One. Two.\n", ":param x: One.\n          Two.\n", id="field"),
        pytest.param(
            ":param x: One. It\n    wraps.\n",
            ":param x: One.\n    It wraps.\n",
            id="field-keeps-its-indentation",
        ),
        pytest.param(
            ":param x: One. Two.\n\n    Details.\n",
            ":param x: One.\n    Two.\n\n    Details.\n",
            id="field-follows-its-body",
        ),
        pytest.param(".. note:: One. Two.\n", ".. note:: One.\n          Two.\n", id="directive"),
        pytest.param(
            ".. note:: One. Two.\n\n   More.\n",
            ".. note:: One.\n   Two.\n\n   More.\n",
            id="directive-follows-its-body",
        ),
        pytest.param(
            ".. note::\n\n   One. Two.\n", ".. note::\n\n   One.\n   Two.\n", id="content"
        ),
        pytest.param(".. [1] One. Two.\n", ".. [1] One.\n       Two.\n", id="footnote"),
        pytest.param("-a, --all  One. Two.\n", "-a, --all  One.\n           Two.\n", id="option"),
        pytest.param(
            "--out=<file>  One. Two.\n",
            "--out=<file>  One.\n              Two.\n",
            id="option-with-angle-bracket",
        ),
        pytest.param("term\n   One. Two.\n", "term\n   One.\n   Two.\n", id="definition"),
        pytest.param(
            "Intro.\n\n   Quoted one. Quoted two.\n",
            "Intro.\n\n   Quoted one.\n   Quoted two.\n",
            id="block-quote",
        ),
        pytest.param(
            ".. [1] Footnote. See:\n\n    * https://example.com\n",
            ".. [1] Footnote.\n    See:\n\n    * https://example.com\n",
            id="footnote-follows-its-body",
        ),
    ],
)
def test_new_lines_stay_in_the_body_of_their_marker(text, expected):
    assert fix(text) == expected


def test_list_items_keep_sentences_but_join_wrapped_lines():
    text = "- One. Two\n  wrapped.\n#. Three. Four.\n"
    assert fix(text) == "- One. Two wrapped.\n#. Three. Four.\n"


def test_split_lists_option_splits_inside_items_with_matching_indent():
    text = "- One. Two.\n#. Three. Four.\n"
    assert fix(text, split_lists=True) == "- One.\n  Two.\n#. Three.\n   Four.\n"


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("Title. Two\n==========\n", id="title"),
        pytest.param("==========\nTitle. Two\n==========\n", id="overlined-title"),
        pytest.param("Code::\n\n    x = 1. Y\n    more\n", id="literal-block"),
        pytest.param(".. a comment. Spanning\n   lines.\n", id="comment"),
        pytest.param(".. versionadded:: 1.0\n\n   Added this. Also\n   that.\n", id="unknown"),
        pytest.param(".. code:: python\n\n   x = 1. Y\n", id="code"),
        pytest.param(".. admonition:: Title one. Title two\n\n   Body.\n", id="argument"),
        pytest.param(".. figure:: a.png\n\n   Caption one. Caption two.\n", id="caption"),
        pytest.param(".. |name| replace:: One. Two.\n", id="substitution-definition"),
        pytest.param(".. _target: https://example.com/a.b\n", id="target"),
        pytest.param("| Line one. Two\n| line two.\n", id="line-block"),
        pytest.param(">>> print('a. B')\na. B\n", id="doctest"),
        pytest.param(
            "=====  =====\nA      B\n=====  =====\nx      One. Two.\n=====  =====\n", id="table"
        ),
        pytest.param("+------------+\n| One. Two.  |\n+------------+\n", id="grid-table"),
        pytest.param(
            ".. list-table::\n\n   * - One. Two.\n     - Three\n       four.\n", id="list-table"
        ),
        pytest.param("Paragraph. ::\n\n    code\n", id="expanded-literal-marker"),
    ],
)
def test_non_prose_blocks_are_untouched(text):
    assert fix(text) == text


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("Some text\nmore text.\n==========\n", id="join-would-make-a-title"),
        pytest.param("1. Starts with an enumerator\nand continues.\n", id="join-would-make-a-list"),
        pytest.param("1. Foo. 2. Bar\nmore words.\n", id="split-would-make-a-second-item"),
    ],
)
def test_reflow_that_would_change_the_structure_is_skipped(text):
    assert fix(text) == text


def test_paragraphs_that_keep_the_structure_are_still_reflowed():
    text = "1. Starts with an enumerator\nand continues.\n\nOne. Two.\n"
    assert fix(text) == "1. Starts with an enumerator\nand continues.\n\nOne.\nTwo.\n"


def test_paragraph_with_a_tab_in_its_text_is_left_alone():
    # docutils expands tabs, so the paragraph's text no longer matches the line it came from.
    text = "A\ttab. Two\nwrapped.\n\nOne. Two.\n"
    assert fix(text) == "A\ttab. Two\nwrapped.\n\nOne.\nTwo.\n"


def test_inline_markup():
    text = (
        "See `the page <https://a.b/c.d>`_. Then ``x. Y`` here. Done. :func:`f` runs. "
        "|name| too. And `this`__. More.\n"
    )
    assert fix(text) == (
        "See `the page <https://a.b/c.d>`_.\nThen ``x. Y`` here.\nDone.\n:func:`f` runs.\n"
        "|name| too.\nAnd `this`__.\nMore.\n"
    )


@pytest.mark.parametrize(
    ("text", "markdown", "rst"),
    [
        ("Done. :py:func:`f` runs.", 1, 2),
        ("Done. |name| runs.", 1, 2),
        ("See `this`__. More.", 1, 2),
        ("#. Item text. Second.", 2, 2),
    ],
)
def test_split_sentences_by_markup(text, markdown, rst):
    assert len(split_sentences(text=text)) == markdown
    assert len(split_sentences(text=text, markup="rst")) == rst


def test_enumerator_at_line_start_is_not_a_sentence():
    assert split_sentences(text="#. Item text. Second.", markup="rst") == [
        "#. Item text.",
        "Second.",
    ]


def test_trailing_parenthetical_reference_stays():
    text = "Added a feature. (`#1 <https://example.com/pull/1>`_)\n"
    assert fix(text) == text


def test_literal_block_marker_stays_on_the_last_sentence():
    text = "First one. Then code::\n\n    x = 1. Y\n"
    assert fix(text) == "First one.\nThen code::\n\n    x = 1. Y\n"


def test_line_starting_with_greater_than_is_text():
    assert fix("The comparison a\n> b holds.\n") == "The comparison a > b holds.\n"


def test_header_paragraph_in_source_order():
    text = "Body. Two.\n\n.. header:: Head one. Head two.\n"
    assert fix(text) == "Body.\nTwo.\n\n.. header:: Head one.\n            Head two.\n"


def test_crlf_bom_and_missing_final_newline_are_preserved():
    text = "﻿One. Two.\r\nThree\r\nwrapped."
    assert fix(text) == "﻿One.\r\nTwo.\r\nThree wrapped."


def test_empty_and_blank_inputs():
    assert fix("") == ""
    assert fix("\n\n") == "\n\n"


def test_unknown_markup_is_rejected():
    with pytest.raises(ValueError, match="unknown markup"):
        reflow(text="One. Two.\n", markup="asciidoc")
