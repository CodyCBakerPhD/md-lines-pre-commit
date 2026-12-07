"""SL001 wrapped-sentence: a line that does not end a sentence is joined with the next."""

import pytest

from sentence_lines import DEFAULT_ABBREVIATIONS, Options, reflow

pytestmark = pytest.mark.ai_generated


def fix(text, /, **kwargs):
    settings = {"abbreviations": sorted(DEFAULT_ABBREVIATIONS), **kwargs}
    return reflow(text=text, options=Options(**settings)).text


def fix_rst(text, /, **kwargs):
    settings = {"abbreviations": sorted(DEFAULT_ABBREVIATIONS), **kwargs}
    return reflow(text=text, options=Options(**settings), markup="rst").text


def test_wrapped_sentence_is_joined():
    assert fix("One sentence\nwrapped over lines.\n") == "One sentence wrapped over lines.\n"


def test_existing_break_after_sentence_end_is_kept():
    text = "Ends here.\nStarts here.\n"
    assert fix(text) == text


@pytest.mark.parametrize("keep", [";", ".!?;"])
def test_break_after_semicolon_is_joined_by_default_and_kept_when_asked(keep):
    text = "A clause;\nanother clause.\nNext.\n"
    assert fix(text) == "A clause; another clause.\nNext.\n"
    assert fix(text, keep_breaks_after=keep) == text


def test_break_after_a_sentence_end_is_kept_whatever_else_is_asked():
    assert fix("One.\nTwo!\nThree?\nFour.\n", keep_breaks_after="") == "One.\nTwo!\nThree?\nFour.\n"


def test_hard_line_breaks_are_kept():
    assert fix("Line one  \nline two.\n") == "Line one  \nline two.\n"
    assert fix("Line one\\\nline two.\n") == "Line one\\\nline two.\n"
    assert fix("Not a break\\\\\nline two.\n") == "Not a break\\\\ line two.\n"


def test_continuation_line_starting_with_link_is_joined():
    text = "See the results in\n[the repo](https://example.com/r.git).\n"
    assert fix(text) == "See the results in [the repo](https://example.com/r.git).\n"


def test_lazy_block_quote_continuation_gains_marker():
    assert fix("> Quote one\ncontinues lazily.\n") == "> Quote one continues lazily.\n"


def test_lazy_continuation_belongs_to_the_list_item():
    # A wrapped sentence is joined; a kept break is re-indented into the item.
    assert fix("- One. Two\nlazy line.\n") == "- One. Two lazy line.\n"
    assert fix("- One. Two.\nlazy line.\n") == "- One. Two.\n  lazy line.\n"


def test_line_starting_with_greater_than_is_text_in_rst():
    assert fix_rst("The comparison a\n> b holds.\n") == "The comparison a > b holds.\n"


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("Some text\nmore text.\n==========\n", id="join-would-make-a-title"),
        pytest.param("1. Starts with an enumerator\nand continues.\n", id="join-would-make-a-list"),
    ],
)
def test_join_that_would_change_the_structure_is_skipped_in_rst(text):
    assert fix_rst(text) == text


def test_wrapped_sentence_is_joined_in_rst():
    assert fix_rst("One sentence\nwrapped over lines.\n") == "One sentence wrapped over lines.\n"
