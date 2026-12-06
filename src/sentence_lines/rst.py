"""Find the paragraphs of a reStructuredText document with docutils.

docutils reports the line each paragraph starts on and keeps its text. That text is checked
against the source before the paragraph is used, so a paragraph that cannot be located exactly
is left alone. The document is parsed without transforms, so the tree holds only what the
source says.
"""

import collections.abc

import docutils.nodes
import docutils.utils

from . import globals as g
from .models import Paragraph


def parse(lines: list[str], /) -> docutils.nodes.document:
    document = docutils.utils.new_document("<sentence-lines>", g.RST_SETTINGS)
    g.RST_PARSER.parse("\n".join(lines), document)
    return document


def _ancestors(node: docutils.nodes.Node, /) -> collections.abc.Iterator[docutils.nodes.Element]:
    parent = node.parent
    while parent is not None:
        yield parent
        parent = parent.parent


def _prefix(*, line: str, text: str) -> str | None:
    """What precedes ``text`` at the end of ``line``, or None if the line does not end with it."""
    stripped = line.rstrip()
    if not text or not stripped.endswith(text):
        return None
    return stripped[: len(stripped) - len(text)]


def _body_indentation(*, node: docutils.nodes.paragraph, lines: list[str]) -> str | None:
    """Indentation of the body that a paragraph on one line opens after a marker.

    The parent element holds the body's text with its indentation removed. The first of its
    later lines that starts flush left sits exactly at the body's indentation.
    """
    body = node.parent.rawsource.split("\n") if node.parent.rawsource else []
    if not body or body[0] != node.rawsource:
        return None
    for index, text in enumerate(body[1:], start=node.line):
        if text and not text[0].isspace():
            prefix = _prefix(line=lines[index], text=text) if index < len(lines) else None
            return prefix if prefix is not None and not prefix.strip() else None
    return None


def _continuation_prefix(
    *, node: docutils.nodes.paragraph, lines: list[str], prefixes: list[str]
) -> str:
    if len(prefixes) > 1:
        return prefixes[1]
    if not prefixes[0].strip():
        return prefixes[0]
    body = _body_indentation(node=node, lines=lines)
    if body is not None:
        return body
    # With nothing else in the body to go by, spaces up to the text suit every marker.
    return " " * len(prefixes[0].expandtabs(8))


def _locate(*, node: docutils.nodes.paragraph, lines: list[str]) -> Paragraph | None:
    """The paragraph's position, or None when its text is not exactly where docutils says."""
    texts = node.rawsource.split("\n")
    start = node.line - 1
    source = lines[start : start + len(texts)]
    if len(source) != len(texts):
        return None
    prefixes = [_prefix(line=line, text=text) for line, text in zip(source, texts, strict=True)]
    if any(prefix is None for prefix in prefixes):
        return None
    # Lines after the first are flush with each other, so only indentation may precede them.
    if any(prefix.strip() for prefix in prefixes[1:]):
        return None

    starts_item = (
        isinstance(node.parent, docutils.nodes.list_item)
        and node.parent.children[0] is node
        and bool(prefixes[0].strip())
    )
    paragraph = Paragraph(
        start=start,
        end=start + len(texts),
        in_list=any(
            isinstance(ancestor, docutils.nodes.list_item) for ancestor in _ancestors(node)
        ),
        starts_item=starts_item,
        prefix_length=len(prefixes[0]),
        continuation_prefix=_continuation_prefix(node=node, lines=lines, prefixes=prefixes),
    )
    return paragraph


def find_paragraphs(*, document: docutils.nodes.document, lines: list[str]) -> list[Paragraph]:
    """The paragraphs whose lines may be reflowed, in source order.

    Paragraphs in table cells are skipped, as are those docutils made up itself, such as the
    text of its error messages.
    """
    paragraphs = []
    for node in document.findall(docutils.nodes.paragraph):
        if node.line is None or not node.rawsource:
            continue
        if any(isinstance(ancestor, docutils.nodes.table) for ancestor in _ancestors(node)):
            continue
        paragraph = _locate(node=node, lines=lines)
        if paragraph is not None:
            paragraphs.append(paragraph)
    # Headers and footers sit at the top of the tree wherever they are in the source.
    paragraphs.sort(key=lambda paragraph: paragraph.start)
    return paragraphs


def _walk(node: docutils.nodes.Node, /) -> collections.abc.Iterator[str]:
    if isinstance(node, docutils.nodes.Text):
        yield " ".join(node.astext().split())
    elif not isinstance(node, docutils.nodes.system_message):
        yield f"<{node.tagname}>"
        for child in node.children:
            yield from _walk(child)
        yield f"</{node.tagname}>"


def structure(document: docutils.nodes.document, /) -> list[str]:
    """The document tree as tags and text, with runs of whitespace collapsed.

    Two documents with the same structure differ at most in where their lines break. Messages
    docutils adds about problems in the source are left out, since they quote line numbers.
    """
    tokens = list(_walk(document))
    return tokens
