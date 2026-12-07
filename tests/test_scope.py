"""Where the rules apply: only the lines of paragraphs are ever touched."""

import pytest

from sentence_lines import DEFAULT_ABBREVIATIONS, Options, reflow

pytestmark = pytest.mark.ai_generated


def fix(text, /, **kwargs):
    settings = {"abbreviations": sorted(DEFAULT_ABBREVIATIONS), **kwargs}
    return reflow(text=text, options=Options(**settings)).text


def fix_rst(text, /, **kwargs):
    settings = {"abbreviations": sorted(DEFAULT_ABBREVIATIONS), **kwargs}
    return reflow(text=text, options=Options(**settings), markup="rst").text


@pytest.mark.parametrize(
    "text",
    [
        "```\ncode. More code\nwrapped.\n```\n",
        "~~~python\nx = 1. y = 2\n~~~\n",
        "    indented code. Not\n    prose.\n",
        "| a | b |\n|---|---|\n| one. two | three\n",
        "# Heading one. Heading two\n",
        "Setext heading. Two\n===================\n",
        "<div>\nhtml block. Two\n</div>\n",
        "<!-- a comment. spanning\nlines -->\n",
        "[ref]: https://example.com/a.b.c\n",
        "---\ntitle: Front matter. Not prose\nauthor: x\n---\n",
        '+++\ntitle = "Toml front matter. Two"\n+++\n',
        "![alt text. more](image.png)\n",
        "***\n",
    ],
)
def test_non_prose_blocks_are_untouched(text):
    assert fix(text) == text


def test_front_matter_followed_by_prose():
    text = "---\ntitle: x\n---\n\nOne. Two.\n"
    assert fix(text) == "---\ntitle: x\n---\n\nOne.\nTwo.\n"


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
def test_non_prose_blocks_are_untouched_in_rst(text):
    assert fix_rst(text) == text


def test_paragraphs_that_keep_the_structure_are_still_reflowed_in_rst():
    text = "1. Starts with an enumerator\nand continues.\n\nOne. Two.\n"
    assert fix_rst(text) == "1. Starts with an enumerator\nand continues.\n\nOne.\nTwo.\n"


def test_paragraph_with_a_tab_in_its_text_is_left_alone_in_rst():
    # docutils expands tabs, so the paragraph's text no longer matches the line it came from.
    text = "A\ttab. Two\nwrapped.\n\nOne. Two.\n"
    assert fix_rst(text) == "A\ttab. Two\nwrapped.\n\nOne.\nTwo.\n"
