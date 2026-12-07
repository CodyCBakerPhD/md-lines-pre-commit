"""SL002 multiple-sentences: a line that holds several sentences is split."""

import pytest

from sentence_lines import DEFAULT_ABBREVIATIONS, Options, reflow, split_sentences
from sentence_lines.cli import main

pytestmark = pytest.mark.ai_generated


def fix(text, /, **kwargs):
    settings = {"abbreviations": sorted(DEFAULT_ABBREVIATIONS), **kwargs}
    return reflow(text=text, options=Options(**settings)).text


def fix_rst(text, /, **kwargs):
    settings = {"abbreviations": sorted(DEFAULT_ABBREVIATIONS), **kwargs}
    return reflow(text=text, options=Options(**settings), markup="rst").text


def write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_two_sentences_are_split():
    assert fix("First one. Second one.\n") == "First one.\nSecond one.\n"


def test_list_items_keep_sentences_but_join_wrapped_lines():
    text = "- First item. Still first\n  item wrapped.\n- Second item. Also here.\n"
    assert fix(text) == "- First item. Still first item wrapped.\n- Second item. Also here.\n"


def test_split_lists_option_splits_inside_items_with_matching_indent():
    text = "- First item. Still first.\n1. Numbered. Twice.\n"
    assert fix(text, split_lists=True) == (
        "- First item.\n  Still first.\n1. Numbered.\n   Twice.\n"
    )


def test_nested_list_and_loose_item_paragraph():
    text = "- outer\n  - inner one\n    wrapped\n\n  Second paragraph of outer. Two.\n"
    assert fix(text, split_lists=True) == (
        "- outer\n  - inner one wrapped\n\n  Second paragraph of outer.\n  Two.\n"
    )


def test_block_quote_keeps_marker_on_new_lines():
    text = "> Quote one\n> continues. Quote two.\n"
    assert fix(text) == "> Quote one continues.\n> Quote two.\n"


def test_list_inside_block_quote():
    text = "> - item one\n>   wrapped. Two.\n"
    assert fix(text, split_lists=True) == "> - item one wrapped.\n>   Two.\n"


def test_punctuation_inside_inline_constructs_is_ignored():
    text = (
        "Run `a.b. Then` first. Visit https://x.y/z.html. "
        "See [Fig. 1. Caption](https://a.b/c.d). Use <https://e.f/g.h>. "
        "And $x. Y$ math. Done.\n"
    )
    assert fix(text) == (
        "Run `a.b. Then` first.\nVisit https://x.y/z.html.\n"
        "See [Fig. 1. Caption](https://a.b/c.d).\nUse <https://e.f/g.h>.\n"
        "And $x. Y$ math.\nDone.\n"
    )


def test_abbreviations_initials_and_numbers_do_not_split():
    text = (
        "Use e.g. Python or vs. Rust. By J. Smith et al. In the U.S. Agency. Version 2.0 is out.\n"
    )
    assert fix(text) == (
        "Use e.g. Python or vs. Rust.\nBy J. Smith et al. In the U.S. "
        "Agency.\nVersion 2.0 is out.\n"
    )


def test_custom_abbreviations():
    text = "See Chap. Three. Done.\n"
    assert fix(text) == "See Chap.\nThree.\nDone.\n"
    assert fix(text, abbreviations=["chap."]) == "See Chap. Three.\nDone.\n"


@pytest.mark.parametrize("word", ["chap.", "chap", "Chap", "CHAP."])
def test_custom_abbreviation_needs_no_period_and_ignores_case(word):
    assert fix("See Chap. Three. Done.\n", abbreviations=[word]) == "See Chap. Three.\nDone.\n"


def test_dotted_abbreviations_are_detected_without_the_list():
    assert fix("Use e.g. Python.\n", abbreviations=[]) == "Use e.g. Python.\n"


def test_bold_label_and_unbalanced_markup_do_not_split():
    assert fix("**Note.** This stays. This moves.\n") == "**Note.** This stays.\nThis moves.\n"
    assert fix("**Bold. Still bold.** After.\n") == "**Bold. Still bold.**\nAfter.\n"
    assert fix("(A parenthesis. Still inside.) Outside.\n") == (
        "(A parenthesis. Still inside.)\nOutside.\n"
    )


@pytest.mark.parametrize("brackets", ["()", "[]"])
def test_bracket_opened_on_the_previous_line_does_not_prevent_splits(brackets):
    opener, closer = brackets
    text = f"Write it to a file {opener}e.g.\n`a.tex`{closer} and include it. Wire it in. Done.\n"
    assert fix(text) == (
        f"Write it to a file {opener}e.g.\n"
        f"`a.tex`{closer} and include it.\nWire it in.\nDone.\n"
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            "Added a feature. ([#1](https://example.com/pull/1))",
            ["Added a feature. ([#1](https://example.com/pull/1))"],
            id="link",
        ),
        pytest.param("Added a feature. (#1)", ["Added a feature. (#1)"], id="plain"),
        pytest.param("One. Two. (#1)", ["One.", "Two. (#1)"], id="after-the-last-sentence"),
        pytest.param("One. (Version 1.2)", ["One. (Version 1.2)"], id="period-inside"),
        pytest.param("One. (A (nested) aside)", ["One. (A (nested) aside)"], id="nested"),
        pytest.param("One. (See the docs.)", ["One.", "(See the docs.)"], id="sentence"),
        pytest.param("One. (*Really?*)", ["One.", "(*Really?*)"], id="emphasized-sentence"),
        pytest.param("One. (#1) Two.", ["One.", "(#1) Two."], id="followed-by-a-sentence"),
        pytest.param("One. (#1) (#2)", ["One.", "(#1) (#2)"], id="two-groups"),
    ],
)
def test_trailing_parenthetical_stays_unless_it_is_a_sentence(text, expected):
    assert split_sentences(text=text) == expected


def test_trailing_parenthetical_stays_in_split_list_items():
    text = "- Added a feature. It works. ([#1](https://example.com/pull/1))\n"
    assert fix(text, split_lists=True) == (
        "- Added a feature.\n  It works. ([#1](https://example.com/pull/1))\n"
    )


def test_closing_quotes_and_parentheses_after_punctuation():
    assert fix('He said "Go." Then left.\n') == 'He said "Go."\nThen left.\n'
    assert fix("It works (mostly). Really.\n") == "It works (mostly).\nReally.\n"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Wait... What now? Yes.\n", "Wait... What now?\nYes.\n"),
        ('Rendered as *"... A.B. (lead)"* here.\n', 'Rendered as *"... A.B. (lead)"* here.\n'),
        ("It trails off.... Then it ends.\n", "It trails off....\nThen it ends.\n"),
        ("Really...? Yes.\n", "Really...?\nYes.\n"),
        ("Wait...\nThis is a new sentence.\n", "Wait...\nThis is a new sentence.\n"),
    ],
)
def test_ellipsis_neither_splits_nor_joins(text, expected):
    assert fix(text) == expected


def test_enumerator_at_line_start_is_not_a_sentence():
    assert fix("1. Not a list item because of the\\\nescape. Done.\n") != ""
    assert split_sentences(text="3. Item text. Second.") == ["3. Item text.", "Second."]
    assert split_sentences(text="4a. Item text. Second.") == ["4a. Item text.", "Second."]


def test_lowercase_after_period_does_not_split():
    assert fix("Save as .md files. ok\n") == "Save as .md files. ok\n"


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
def test_new_lines_stay_in_the_body_of_their_marker_in_rst(text, expected):
    assert fix_rst(text) == expected


def test_list_items_keep_sentences_but_join_wrapped_lines_in_rst():
    text = "- One. Two\n  wrapped.\n#. Three. Four.\n"
    assert fix_rst(text) == "- One. Two wrapped.\n#. Three. Four.\n"


def test_split_lists_option_splits_inside_items_with_matching_indent_in_rst():
    text = "- One. Two.\n#. Three. Four.\n"
    assert fix_rst(text, split_lists=True) == "- One.\n  Two.\n#. Three.\n   Four.\n"


def test_inline_markup_in_rst():
    text = (
        "See `the page <https://a.b/c.d>`_. Then ``x. Y`` here. Done. :func:`f` runs. "
        "|name| too. And `this`__. More.\n"
    )
    assert fix_rst(text) == (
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


def test_enumerator_at_line_start_is_not_a_sentence_in_rst():
    assert split_sentences(text="#. Item text. Second.", markup="rst") == [
        "#. Item text.",
        "Second.",
    ]


def test_trailing_parenthetical_reference_stays_in_rst():
    text = "Added a feature. (`#1 <https://example.com/pull/1>`_)\n"
    assert fix_rst(text) == text


def test_literal_block_marker_stays_on_the_last_sentence_in_rst():
    text = "First one. Then code::\n\n    x = 1. Y\n"
    assert fix_rst(text) == "First one.\nThen code::\n\n    x = 1. Y\n"


def test_header_paragraph_in_source_order_in_rst():
    text = "Body. Two.\n\n.. header:: Head one. Head two.\n"
    assert fix_rst(text) == "Body.\nTwo.\n\n.. header:: Head one.\n            Head two.\n"


@pytest.mark.parametrize("word", ["chap.", "chap", "Chap  # with a comment"])
def test_abbreviations_file(tmp_path, word):
    words = write(tmp_path, "abbr.txt", f"# comment\n{word}\n\n")
    path = write(tmp_path, "a.md", "See Chap. Three.\n")
    assert main(["--abbreviations-file", str(words), str(path)]) == 0


def test_no_default_abbreviations(tmp_path):
    path = write(tmp_path, "a.md", "Use etc. Python.\n")
    assert main(["--no-default-abbreviations", str(path)]) == 1
    assert path.read_text() == "Use etc.\nPython.\n"


@pytest.mark.parametrize(
    "text",
    [pytest.param("1. Foo. 2. Bar\nmore words.\n", id="split-would-make-a-second-item")],
)
def test_split_that_would_change_the_structure_is_skipped_in_rst(text):
    assert fix_rst(text) == text


def test_two_sentences_are_split_in_rst():
    assert fix_rst("First one. Second one.\n") == "First one.\nSecond one.\n"
