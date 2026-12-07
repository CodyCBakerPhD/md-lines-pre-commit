"""Command line entry point, also what pre-commit runs."""

import argparse
import collections.abc
import difflib
import pathlib
import sys

from ._version import __version__
from .globals import DEFAULT_ABBREVIATIONS, SUFFIX_MARKUPS, Markup
from .models import Options
from .reflow import _ProblemError, reflow


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sentence-lines",
        description=(
            "Put each sentence of a Markdown or reStructuredText file on its own line. "
            "Wrapped sentences are joined, lines holding several sentences are split; code, "
            "tables, headings, HTML, directives and front matter are never touched. Files "
            "that needed changes are rewritten and the exit status is 1, as pre-commit expects."
        ),
    )
    parser.add_argument(
        "files",
        nargs="*",
        help="Markdown (.md, .markdown) or reStructuredText (.rst, .rest) files to check",
    )
    parser.add_argument("--check", action="store_true", help="only report, do not rewrite any file")
    parser.add_argument(
        "--diff",
        action="store_true",
        help="print a unified diff of the changes instead of rewriting any file",
    )
    parser.add_argument("--quiet", action="store_true", help="do not list the problems found")
    parser.add_argument(
        "--split-lists",
        action="store_true",
        help=(
            "also split sentences inside list items "
            "(by default an item keeps its sentences on one line)"
        ),
    )
    parser.add_argument(
        "--keep-breaks-after",
        default="",
        metavar="CHARS",
        help=(
            "also keep an existing line break after any of these characters, such as ';' "
            "(a break after '.', '!' or '?' is always kept)"
        ),
    )
    parser.add_argument(
        "--abbreviations",
        default="",
        metavar="LIST",
        help=(
            "comma-separated abbreviations that do not end a sentence, added to the built-in "
            "list (the trailing period is optional)"
        ),
    )
    parser.add_argument(
        "--abbreviations-file",
        metavar="PATH",
        help="file with one such abbreviation per line (blank lines and # comments are ignored)",
    )
    parser.add_argument(
        "--no-default-abbreviations",
        action="store_true",
        help="start from an empty abbreviation list instead of the built-in one",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _options_from(args: argparse.Namespace, /) -> Options:
    abbreviations = set() if args.no_default_abbreviations else set(DEFAULT_ABBREVIATIONS)
    abbreviations.update(
        word.strip().lower() for word in args.abbreviations.split(",") if word.strip()
    )
    if args.abbreviations_file:
        with open(args.abbreviations_file, encoding="utf-8") as handle:
            for line in handle:
                word = line.split("#", 1)[0].strip().lower()
                if word:
                    abbreviations.add(word)
    return Options(
        split_lists=args.split_lists,
        keep_breaks_after=args.keep_breaks_after,
        abbreviations=sorted(abbreviations),
    )


def _markup_of(path: str, /) -> Markup:
    """The markup of a file, from its suffix. Raise ValueError for an unsupported suffix."""
    suffix = pathlib.PurePath(path).suffix.lower()
    if suffix not in SUFFIX_MARKUPS:
        supported = ", ".join(list(SUFFIX_MARKUPS)[:-1]) + " or " + list(SUFFIX_MARKUPS)[-1]
        raise ValueError(f"unsupported file type, expected a name ending in {supported}")
    markup = SUFFIX_MARKUPS[suffix]
    return markup


def _read(path: str, /) -> str:
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8")


def _write(*, path: str, text: str) -> None:
    with open(path, "wb") as handle:
        handle.write(text.encode("utf-8"))


def main(argv: collections.abc.Sequence[str] | None = None, /) -> int:
    args = _build_parser().parse_args(argv)
    options = _options_from(args)

    # As in ruff and black, --diff shows the changes instead of making them.
    rewrites = not (args.check or args.diff)
    changed = 0
    errors = 0
    for path in args.files:
        try:
            markup = _markup_of(path)
            original = _read(path)
            result = reflow(text=original, options=options, markup=markup)
        except _ProblemError as error:
            problem = error.problem
            print(f"{path}:{problem.line}: {problem.code} {problem.message}", file=sys.stderr)
            errors += 1
            continue
        except (OSError, ValueError) as error:
            print(f"{path}: {error}", file=sys.stderr)
            errors += 1
            continue
        if result.text == original:
            continue
        changed += 1
        if not args.quiet:
            for problem in result.problems:
                print(f"{path}:{problem.line}: {problem.code} {problem.message}")
        if args.diff:
            sys.stdout.writelines(
                difflib.unified_diff(
                    original.splitlines(keepends=True),
                    result.text.splitlines(keepends=True),
                    fromfile=path,
                    tofile=path,
                )
            )
        if rewrites:
            _write(path=path, text=result.text)

    if changed and not args.quiet:
        verb = "rewritten" if rewrites else "would be rewritten"
        noun = "file" if changed == 1 else "files"
        print(f"{changed} {noun} {verb} so that each sentence is on its own line.")
    if errors:
        return 2
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
