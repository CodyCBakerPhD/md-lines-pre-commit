"""Sphinx extension for the rule pages: an ``example`` directive and three roles.

The ``example`` directive runs ``sentence-lines`` on its content while the docs are built and shows
the file before and after, so an example always shows what the hook really does. Its argument is
passed to the command. The ``file`` option names the file, whose suffix chooses the markup as it
does for the command. The command and what it prints are shown when the ``output`` flag is set,
when there is an argument, and when the command refuses the file, since there is no "after" then.

The ``test`` role links to a test in ``tests/`` on GitHub, at the line of the function or, with a
case id in brackets, at the line of that ``pytest.param``. For example
``{test}`test_sl002_multiple_sentences.py::test_trailing_parenthetical_stays_unless_it_is_a_sentence[plain]```.
The link reads as written, like a pytest node id. A test that cannot be found is a warning, which
fails the build on Read the Docs.

The ``markup`` role shows a badge for each markup, set apart for those a rule applies to, as in
``{markup}`markdown,rst``` or ``{markup}`markdown```. The ``fix`` role shows whether the hook fixes
what a rule reports, as ``{fix}`yes``` or ``{fix}`no```.
"""

import ast
import contextlib
import functools
import io
import os
import pathlib
import shlex
import tempfile

import docutils.nodes
import docutils.parsers.rst.directives
import sphinx.application
import sphinx.directives.code
import sphinx.util.docutils
import sphinx.util.logging

import sentence_lines.cli

REPOSITORY = "https://github.com/CodyCBakerPhD/sentence-lines-pre-commit"
ROOT = pathlib.Path(__file__).resolve().parents[2]
# On Read the Docs, link to the commit that was built, so that the line numbers stay right.
REF = os.environ.get("READTHEDOCS_GIT_COMMIT_HASH", "main")
LANGUAGES = {".md": "markdown", ".rst": "rst"}
# The markups a rule can apply to, with the labels of their badges, in the order shown.
MARKUPS = {"markdown": "Markdown", "rst": "reST"}
# The badge for whether the hook fixes what a rule reports.
FIXES = {"yes": ("Fixable", "fixable"), "no": ("Not fixable", "not-fixable")}

logger = sphinx.util.logging.getLogger(__name__)


def _run(*, args: list[str], name: str, text: str) -> tuple[int, str, str]:
    """Run the command on ``text`` saved as ``name``.

    Return its exit status, what it printed and the file afterwards. Raise ValueError if the
    command rejects its arguments.
    """
    printed = io.StringIO()
    with tempfile.TemporaryDirectory() as directory:
        path = pathlib.Path(directory) / name
        path.write_text(text, encoding="utf-8")
        # Run from the file's directory so that messages name the file as the reader would.
        try:
            with (
                contextlib.chdir(directory),
                contextlib.redirect_stdout(printed),
                contextlib.redirect_stderr(printed),
            ):
                status = sentence_lines.cli.main([*args, name])
        except SystemExit as error:
            raise ValueError(printed.getvalue().strip()) from error
        after = path.read_text(encoding="utf-8")
    return status, printed.getvalue(), after


class Example(sphinx.util.docutils.SphinxDirective):
    has_content = True
    optional_arguments = 1
    final_argument_whitespace = True
    option_spec = {
        "file": docutils.parsers.rst.directives.unchanged_required,
        "output": docutils.parsers.rst.directives.flag,
    }

    def run(self) -> list[docutils.nodes.Node]:
        name = self.options.get("file", "example.md")
        language = LANGUAGES[pathlib.PurePath(name).suffix]
        args = shlex.split(self.arguments[0]) if self.arguments else []
        before = "\n".join(self.content) + "\n"
        try:
            status, printed, after = _run(args=args, name=name, text=before)
        except ValueError as error:
            raise self.error(str(error)) from error

        blocks = [self._block(text=before, language=language, caption="Before", numbered=True)]
        if "output" in self.options or args or status == 2:
            command = shlex.join(["sentence-lines", *args, name])
            blocks.append(
                self._block(
                    text=f"$ {command}\n{printed}",
                    language="console",
                    caption=f"Exit status {status}",
                    numbered=False,
                )
            )
        if status != 2:
            caption = "After" if after != before else "After, unchanged"
            blocks.append(
                self._block(text=after, language=language, caption=caption, numbered=True)
            )
        return blocks

    def _block(
        self, *, text: str, language: str, caption: str, numbered: bool
    ) -> docutils.nodes.Element:
        code = text.removesuffix("\n")
        # Numbered like a file on GitHub, so that each sentence's line is easy to see and the
        # line numbers in the command's messages are easy to follow.
        literal = docutils.nodes.literal_block(code, code, language=language, linenos=numbered)
        self.set_source_info(literal)
        return sphinx.directives.code.container_wrapper(self, literal, caption)


@functools.cache
def _parse(path: pathlib.Path, /) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"))


def _has_id(*, call: ast.Call, case: str) -> bool:
    return any(
        keyword.arg == "id"
        and isinstance(keyword.value, ast.Constant)
        and keyword.value.value == case
        for keyword in call.keywords
    )


def _line_of(*, path: pathlib.Path, function: str, case: str) -> int | None:
    """The line of a test function, or of the case with the given id among its decorators."""
    if not path.is_file():
        return None
    test = next(
        (
            node
            for node in _parse(path).body
            if isinstance(node, ast.FunctionDef) and node.name == function
        ),
        None,
    )
    if test is None:
        return None
    if not case:
        return test.lineno
    calls = (
        node
        for decorator in test.decorator_list
        for node in ast.walk(decorator)
        if isinstance(node, ast.Call)
    )
    line = next((call.lineno for call in calls if _has_id(call=call, case=case)), None)
    return line


class TestLink(sphinx.util.docutils.SphinxRole):
    def run(self) -> tuple[list[docutils.nodes.Node], list[docutils.nodes.system_message]]:
        file, _, name = self.text.partition("::")
        function, _, case = name.partition("[")
        label = docutils.nodes.literal(self.text, self.text)
        path = f"tests/{file}"
        line = _line_of(path=ROOT / path, function=function, case=case.removesuffix("]"))
        if line is None:
            logger.warning("no test %s", self.text, location=self.get_location())
            return [label], []
        url = f"{REPOSITORY}/blob/{REF}/{path}#L{line}"
        return [docutils.nodes.reference(self.rawtext, "", label, refuri=url)], []


class MarkupBadges(sphinx.util.docutils.SphinxRole):
    def run(self) -> tuple[list[docutils.nodes.Node], list[docutils.nodes.system_message]]:
        applies = {name.strip() for name in self.text.split(",")}
        unknown = applies - MARKUPS.keys()
        if unknown:
            logger.warning(
                "unknown markup %s", ", ".join(sorted(unknown)), location=self.get_location()
            )
        group = docutils.nodes.inline(classes=["markup-badges"])
        for name, label in MARKUPS.items():
            state = "applies" if name in applies else "does-not-apply"
            group += docutils.nodes.inline(label, label, classes=["markup-badge", name, state])
        return [group], []


class FixBadge(sphinx.util.docutils.SphinxRole):
    def run(self) -> tuple[list[docutils.nodes.Node], list[docutils.nodes.system_message]]:
        answer = self.text.strip()
        if answer not in FIXES:
            logger.warning("fix is %r, expected yes or no", answer, location=self.get_location())
            answer = "no"
        label, state = FIXES[answer]
        return [docutils.nodes.inline(label, label, classes=["fix-badge", state])], []


def setup(app: sphinx.application.Sphinx, /) -> dict[str, bool]:
    app.add_directive("example", Example)
    app.add_role("test", TestLink())
    app.add_role("markup", MarkupBadges())
    app.add_role("fix", FixBadge())
    return {"parallel_read_safe": True, "parallel_write_safe": True}
