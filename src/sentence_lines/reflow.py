"""Reflow Markdown or reStructuredText prose so that each sentence sits on its own line.

Block structure (paragraphs, list items, block quotes, headings, tables, code, HTML, link
reference definitions, directives) comes from a parser, so only the lines of real paragraphs
are ever touched. Markdown is parsed with a CommonMark parser and reStructuredText with
docutils. Inside a paragraph, wrapped sentences are joined back onto one line and lines
holding several sentences are split.

The data model (Options, Problem, Result, Paragraph) is generated from the LinkML schema in
``schema/sentence_lines.yaml``; the constants live in ``globals.py``.
"""

import re
import typing

import markdown_it.token

from . import globals as g
from . import rst
from .models import Options, Paragraph, Problem, Result


class _ProblemError(ValueError):
    """A problem that keeps a text from being reflowed at all."""

    def __init__(self, problem: Problem, /) -> None:
        super().__init__(f"line {problem.line}: {problem.code} {problem.message}")
        self.problem = problem


# A paragraph, the lines that replace it and the problems that were found in it.
_Edit: typing.TypeAlias = tuple[Paragraph, list[str], list[Problem]]


def _mask_inline(text: str, /) -> str:
    """Replace the inside of inline code, links, HTML, URLs and math with ``x``."""

    def keep_edges(*, match: re.Match[str], edge: int) -> str:
        whole = match.group()
        inner = len(whole) - 2 * edge
        return whole[:edge] + "x" * inner + whole[len(whole) - edge :]

    text = g.CODE_SPAN_RE.sub(lambda m: m.group(1) + "x" * len(m.group(2)) + m.group(1), text)
    text = g.HTML_COMMENT_RE.sub(lambda m: "x" * len(m.group()), text)
    text = g.ANGLE_RE.sub(lambda m: "x" * len(m.group()), text)
    text = g.LINK_DESTINATION_RE.sub(lambda m: keep_edges(match=m, edge=2), text)
    text = g.REFERENCE_LABEL_RE.sub(lambda m: keep_edges(match=m, edge=2), text)
    text = g.URL_RE.sub(lambda m: "x" * len(m.group()), text)
    text = g.MATH_RE.sub(lambda m: "x" * len(m.group()), text)
    return text


def _starts_sentence(*, masked: str, position: int, markup: g.Markup) -> bool:
    following = masked[position]
    if following.isupper() or following.isdigit() or following in g.OPENERS:
        return True
    return markup == "rst" and g.RST_SENTENCE_START_RE.match(masked, position) is not None


def _is_trailing_parenthetical(rest: str, /) -> bool:
    """Whether ``rest`` is one parenthetical group that holds no sentence, like ``(#1)``.

    A parenthetical sentence such as ``(See the docs.)`` ends with its own punctuation.
    """
    if not rest.startswith("("):
        return False
    group = rest.rstrip()
    if not group.endswith(")"):
        return False
    depth = 0
    for character in group[:-1]:
        depth += {"(": 1, ")": -1}.get(character, 0)
        if depth == 0:
            return False
    if depth != 1:
        return False
    inside = group[1:-1].rstrip().rstrip(g.TRAILING_CLOSERS)
    is_sentence = inside.endswith((".", "!", "?"))
    return not is_sentence


def split_sentences(
    *, text: str, options: Options = g.DEFAULT_OPTIONS, markup: g.Markup = "markdown"
) -> list[str]:
    """Split one line of Markdown or reStructuredText prose into its sentences."""
    # An abbreviation may be given without its trailing period and in any letter case.
    abbreviations = {word.lower().removesuffix(".") + "." for word in options.abbreviations or ()}
    masked = _mask_inline(text)
    sentences: list[str] = []
    start = 0
    for match in g.BOUNDARY_RE.finditer(masked):
        if match.end() >= len(masked):
            break
        if not _starts_sentence(masked=masked, position=match.end(), markup=markup):
            continue
        if _is_trailing_parenthetical(masked[match.end() :]):
            continue
        if match.group().rstrip().rstrip(g.TRAILING_CLOSERS) == "...":
            continue
        chunk = masked[start : match.start(1)]
        # reStructuredText has no __strong__ markup, but `anonymous`__ references end in __.
        unbalanced_underscores = markup == "markdown" and chunk.count("__") % 2
        if chunk.count("**") % 2 or unbalanced_underscores:
            continue
        if chunk.count("[") > chunk.count("]") or chunk.count("(") > chunk.count(")"):
            continue
        if g.BOLD_LABEL_RE.fullmatch(chunk.strip()):
            continue
        words = chunk.split()
        last = words[-1].lstrip("(\"'[*_“‘").rstrip(g.TRAILING_CLOSERS) if words else ""
        if len(words) == 1 and g.ENUMERATOR_RE.fullmatch(last):
            continue
        if last.lower() in abbreviations:
            continue
        if g.DOTTED_ABBREVIATION_RE.fullmatch(last) or g.INITIAL_RE.fullmatch(last):
            continue
        sentences.append(text[start : match.start(1)])
        start = match.end(1)
    sentences.append(text[start:])
    return sentences


def _front_matter_length(lines: list[str], /) -> int:
    """Number of leading lines taken by YAML or TOML front matter, or 0."""
    if not lines:
        return 0
    opener = lines[0].strip()
    if opener == "---":
        closers = ("---", "...")
    elif opener == "+++":
        closers = ("+++",)
    else:
        return 0
    for index in range(1, len(lines)):
        if lines[index].strip() in closers:
            return index + 1
    return 0


def _check_code_block(*, token: markdown_it.token.Token, lines: list[str]) -> None:
    """Raise ValueError if a fenced code block ends early, leaving code to be read as prose.

    For example, a line may be indented less than the list item that holds the block, or lack
    the ``>`` marker of the block quote that holds it. A block without a closing fence that runs
    to the end of the file is valid Markdown.
    """
    start, end = token.map
    is_closed = end - start == token.content.count("\n") + 2
    following = next((index for index in range(end, len(lines)) if lines[index].strip()), None)
    if not is_closed and following is not None:
        raise _ProblemError(
            Problem(
                line=start + 1,
                code=g.CUT_OFF_CODE_BLOCK,
                message=f"code block ends before line {following + 1} without a closing fence, "
                "check the indentation or the > marker there",
            )
        )


def _split_prefix(*, line: str, item_start: bool) -> tuple[str, str]:
    pattern = g.ITEM_PREFIX_RE if item_start else g.LINE_PREFIX_RE
    match = pattern.match(line)
    assert match is not None
    return line[: match.end()], line[match.end() :]


def _continuation_prefix(first_prefix: str, /) -> str:
    """Indentation for the lines after the first in Markdown.

    Block quote markers stay; everything else becomes spaces.
    """
    return "".join(c if c == ">" else " " for c in first_prefix.expandtabs(4))


def _markdown_paragraphs(lines: list[str], /) -> list[Paragraph]:
    skip = _front_matter_length(lines)
    source = "\n".join([""] * skip + lines[skip:]) + "\n"
    tokens = g.PARSER.parse(source)
    item_starts = {token.map[0] for token in tokens if token.type == "list_item_open" and token.map}
    paragraphs = []
    list_depth = 0
    for token in tokens:
        if token.type in ("bullet_list_open", "ordered_list_open"):
            list_depth += 1
        elif token.type in ("bullet_list_close", "ordered_list_close"):
            list_depth -= 1
        elif token.type == "fence":
            _check_code_block(token=token, lines=lines)
        elif token.type == "paragraph_open" and token.map:
            start, end = token.map
            starts_item = start in item_starts
            prefix, _ = _split_prefix(line=lines[start], item_start=starts_item)
            paragraphs.append(
                Paragraph(
                    start=start,
                    end=end,
                    in_list=list_depth > 0,
                    starts_item=starts_item,
                    prefix_length=len(prefix),
                    continuation_prefix=_continuation_prefix(prefix),
                )
            )
    return paragraphs


def _continuation_text(*, line: str, markup: g.Markup) -> str:
    """A paragraph line after the first, without what comes before its text."""
    if markup == "rst":
        # Later lines of a reStructuredText paragraph are only ever indented.
        return line.lstrip(" \t")
    return _split_prefix(line=line, item_start=False)[1]


def _ends_with_hard_break(content: str, /) -> bool:
    if content.endswith("  "):
        return True
    stripped = content.rstrip()
    backslashes = len(stripped) - len(stripped.rstrip("\\"))
    return backslashes % 2 == 1


def _continues_sentence(*, content: str, options: Options) -> bool:
    """Whether the following line continues the sentence that ends on ``content``."""
    if _ends_with_hard_break(content):
        return False
    stripped = content.rstrip().rstrip(g.TRAILING_CLOSERS)
    kept_after = g.SENTENCE_ENDINGS + (options.keep_breaks_after or "")
    return not stripped.endswith(tuple(kept_after))


def _reflow_paragraph(
    *,
    lines: list[str],
    paragraph: Paragraph,
    markup: g.Markup,
    options: Options,
    problems: list[Problem],
) -> list[str]:
    raw = lines[paragraph.start : paragraph.end]
    first_prefix = raw[0][: paragraph.prefix_length]
    contents = [raw[0][paragraph.prefix_length :]]
    contents += [_continuation_text(line=line, markup=markup) for line in raw[1:]]

    joined: list[tuple[int, str]] = []
    for offset, content in enumerate(contents):
        if joined and _continues_sentence(content=joined[-1][1], options=options):
            first_offset, previous = joined[-1]
            problems.append(
                Problem(
                    line=paragraph.start + first_offset + 1,
                    code=g.WRAPPED_SENTENCE,
                    message=f"sentence is wrapped onto line {paragraph.start + offset + 1}",
                )
            )
            joined[-1] = (first_offset, previous.rstrip() + " " + content.strip())
        else:
            joined.append((offset, content))

    out: list[str] = []
    for offset, content in joined:
        body = content.rstrip()
        trailing = content[len(body) :]
        if paragraph.in_list and not options.split_lists:
            sentences = [body]
        else:
            sentences = split_sentences(text=body, options=options, markup=markup)
        if len(sentences) > 1:
            problems.append(
                Problem(
                    line=paragraph.start + offset + 1,
                    code=g.MULTIPLE_SENTENCES,
                    message=f"line holds {len(sentences)} sentences",
                )
            )
        sentences[-1] += trailing
        out.extend(sentences)

    return [first_prefix + out[0]] + [
        paragraph.continuation_prefix + sentence for sentence in out[1:]
    ]


def _apply(*, lines: list[str], edits: list[_Edit]) -> list[str]:
    fixed = list(lines)
    for paragraph, replacement, _ in reversed(edits):
        fixed[paragraph.start : paragraph.end] = replacement
    return fixed


def _keeps_structure(*, lines: list[str], edits: list[_Edit], expected: list[str]) -> bool:
    document = rst.parse(_apply(lines=lines, edits=edits))
    return rst.structure(document) == expected


def _structure_preserving(
    *, lines: list[str], edits: list[_Edit], expected: list[str]
) -> list[_Edit]:
    """The edits that leave the reStructuredText document as it was, but for line breaks.

    In reStructuredText the second line of a paragraph can decide what the paragraph is. A
    reflowed line that looks like a title underline or the next item of an enumerated list
    would turn the paragraph into something else, so such edits are dropped.
    """
    if _keeps_structure(lines=lines, edits=edits, expected=expected):
        return edits
    kept = [
        edit for edit in edits if _keeps_structure(lines=lines, edits=[edit], expected=expected)
    ]
    if _keeps_structure(lines=lines, edits=kept, expected=expected):
        return kept
    return []


def reflow(
    *, text: str, options: Options = g.DEFAULT_OPTIONS, markup: g.Markup = "markdown"
) -> Result:
    """Return the reflowed text and the problems that were found.

    Raise ValueError if a fenced code block ends early and more text follows it, since the rest
    of its code would be read as prose. Also raise it for an unknown ``markup``.
    """
    bom = "﻿" if text.startswith("﻿") else ""
    body = text[len(bom) :]
    newline = "\r\n" if "\r\n" in body else "\n"
    normalized = body.replace("\r\n", "\n")
    has_final_newline = normalized.endswith("\n")
    lines = normalized[:-1].split("\n") if has_final_newline else normalized.split("\n")

    if markup == "markdown":
        paragraphs = _markdown_paragraphs(lines)
    elif markup == "rst":
        document = rst.parse(lines)
        paragraphs = rst.find_paragraphs(document=document, lines=lines)
    else:
        raise ValueError(f"unknown markup {markup!r}, expected 'markdown' or 'rst'")

    edits: list[_Edit] = []
    for paragraph in paragraphs:
        problems: list[Problem] = []
        replacement = _reflow_paragraph(
            lines=lines, paragraph=paragraph, markup=markup, options=options, problems=problems
        )
        if replacement != lines[paragraph.start : paragraph.end]:
            edits.append((paragraph, replacement, problems))
    if markup == "rst" and edits:
        edits = _structure_preserving(lines=lines, edits=edits, expected=rst.structure(document))

    fixed = _apply(lines=lines, edits=edits)
    found = sorted(
        (problem for _, _, problems in edits for problem in problems),
        key=lambda problem: problem.line,
    )
    new_text = newline.join(fixed) + (newline if has_final_newline else "")
    return Result(text=bom + new_text, problems=found)
