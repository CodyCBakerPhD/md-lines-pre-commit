"""What every reflow does, whatever the rule: keep the text's form and report problems."""

import pytest

from sentence_lines import DEFAULT_ABBREVIATIONS, Options, reflow

pytestmark = pytest.mark.ai_generated


def fix(text, /, **kwargs):
    settings = {"abbreviations": sorted(DEFAULT_ABBREVIATIONS), **kwargs}
    return reflow(text=text, options=Options(**settings)).text


def fix_rst(text, /, **kwargs):
    settings = {"abbreviations": sorted(DEFAULT_ABBREVIATIONS), **kwargs}
    return reflow(text=text, options=Options(**settings), markup="rst").text


def test_idempotent_on_its_own_output():
    text = "A first sentence\nthat wraps. A second one! A third?\nAnd a\nfourth.\n"
    once = fix(text)
    assert once == "A first sentence that wraps.\nA second one!\nA third?\nAnd a fourth.\n"
    assert fix(once) == once


def test_problems_report_original_line_numbers():
    result = reflow(text="Intro\n\nOne\nwrapped. Two.\n")
    assert [(p.line, p.code, p.message) for p in result.problems] == [
        (3, "SL001", "sentence is wrapped onto line 4"),
        (3, "SL002", "line holds 2 sentences"),
    ]


def test_crlf_bom_and_missing_final_newline_are_preserved():
    text = "﻿One. Two.\r\nThree\r\nwrapped."
    assert fix(text) == "﻿One.\r\nTwo.\r\nThree wrapped."


def test_empty_and_blank_inputs():
    assert fix("") == ""
    assert fix("\n\n") == "\n\n"


def test_rst_is_reflowed_and_idempotent():
    text = "First one. Second\none wrapped.\n"
    assert fix_rst(text) == "First one.\nSecond one wrapped.\n"
    assert fix_rst(fix_rst(text)) == fix_rst(text)


def test_problems_report_original_line_numbers_in_rst():
    result = reflow(text="Title\n=====\n\nOne\nwrapped. Two.\n", markup="rst")
    assert [(p.line, p.code, p.message) for p in result.problems] == [
        (4, "SL001", "sentence is wrapped onto line 5"),
        (4, "SL002", "line holds 2 sentences"),
    ]


def test_crlf_bom_and_missing_final_newline_are_preserved_in_rst():
    text = "﻿One. Two.\r\nThree\r\nwrapped."
    assert fix_rst(text) == "﻿One.\r\nTwo.\r\nThree wrapped."


def test_empty_and_blank_inputs_in_rst():
    assert fix_rst("") == ""
    assert fix_rst("\n\n") == "\n\n"


def test_unknown_markup_is_rejected():
    with pytest.raises(ValueError, match="unknown markup"):
        reflow(text="One. Two.\n", markup="asciidoc")
