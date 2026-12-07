import subprocess

import pytest

from sentence_lines.cli import main

pytestmark = pytest.mark.ai_generated


def write(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_rewrites_and_exits_one(tmp_path, capsys):
    path = write(tmp_path, "a.md", "One. Two.\n")
    assert main([str(path)]) == 1
    assert path.read_text() == "One.\nTwo.\n"
    out = capsys.readouterr().out
    assert f"{path}:1: SL002 line holds 2 sentences" in out
    assert "1 file rewritten" in out


def test_clean_file_exits_zero(tmp_path, capsys):
    path = write(tmp_path, "a.md", "One.\nTwo.\n")
    assert main([str(path)]) == 0
    assert capsys.readouterr().out == ""


def test_check_mode_does_not_write(tmp_path, capsys):
    path = write(tmp_path, "a.md", "One. Two.\n")
    assert main(["--check", str(path)]) == 1
    assert path.read_text() == "One. Two.\n"
    assert "would be rewritten" in capsys.readouterr().out


@pytest.mark.parametrize("args", [["--diff"], ["--check", "--diff"]])
def test_diff_prints_the_changes_without_writing(tmp_path, capsys, args):
    path = write(tmp_path, "a.md", "One. Two.\n")
    assert main([*args, "--quiet", str(path)]) == 1
    assert path.read_text() == "One. Two.\n"
    out = capsys.readouterr().out
    assert "-One. Two." in out and "+One." in out and "+Two." in out


def test_quiet_has_no_short_form(tmp_path):
    path = write(tmp_path, "a.md", "One. Two.\n")
    with pytest.raises(SystemExit) as exit_info:
        main(["-q", str(path)])
    assert exit_info.value.code == 2
    assert path.read_text() == "One. Two.\n"


def test_options_are_passed_through(tmp_path):
    path = write(tmp_path, "a.md", "- One. Two.\n\nSee Chap. Three.\n")
    main(["--split-lists", "--abbreviations", "chap.", str(path)])
    assert path.read_text() == "- One.\n  Two.\n\nSee Chap. Three.\n"


@pytest.mark.parametrize("word", ["chap.", "chap", "Chap  # with a comment"])
def test_abbreviations_file(tmp_path, word):
    words = write(tmp_path, "abbr.txt", f"# comment\n{word}\n\n")
    path = write(tmp_path, "a.md", "See Chap. Three.\n")
    assert main(["--abbreviations-file", str(words), str(path)]) == 0


def test_no_default_abbreviations(tmp_path):
    path = write(tmp_path, "a.md", "Use etc. Python.\n")
    assert main(["--no-default-abbreviations", str(path)]) == 1
    assert path.read_text() == "Use etc.\nPython.\n"


# A definition list in reStructuredText, but one wrapped paragraph in Markdown.
DEFINITION = "term\n   Definition one. Two.\n"
AS_RST = "term\n   Definition one.\n   Two.\n"
AS_MARKDOWN = "term Definition one.\nTwo.\n"


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("a.rst", AS_RST),
        ("a.REST", AS_RST),
        ("a.md", AS_MARKDOWN),
        ("a.markdown", AS_MARKDOWN),
    ],
)
def test_markup_follows_the_suffix(tmp_path, name, expected):
    path = write(tmp_path, name, DEFINITION)
    assert main([str(path)]) == 1
    assert path.read_text() == expected


@pytest.mark.parametrize("name", ["a.txt", "README"])
def test_unsupported_suffix_is_an_error(tmp_path, capsys, name):
    path = write(tmp_path, name, DEFINITION)
    other = write(tmp_path, "other.md", "One. Two.\n")
    assert main([str(path), str(other)]) == 2
    assert path.read_text() == DEFINITION
    assert other.read_text() == "One.\nTwo.\n"
    assert f"{path}: unsupported file type" in capsys.readouterr().err


def test_missing_file_exits_two(tmp_path, capsys):
    assert main([str(tmp_path / "missing.md")]) == 2
    assert "missing.md" in capsys.readouterr().err


def test_help_lists_the_options_in_the_order_of_the_documented_table(capsys):
    import pathlib
    import re

    with pytest.raises(SystemExit):
        main(["--help"])
    listed = re.findall(r"^  (--[a-z-]+)", capsys.readouterr().out, re.M)
    readme = pathlib.Path(__file__).resolve().parents[1] / "README.md"
    documented = re.findall(r"^\| `(--[a-z-]+)", readme.read_text(), re.M)
    assert [flag for flag in listed if flag != "--version"] == documented


def test_console_entry_point():
    version = subprocess.run(["sentence-lines", "--version"], capture_output=True, text=True)
    assert version.stdout.startswith("sentence-lines ")


def test_version_matches_pyproject():
    import pathlib
    import re

    import sentence_lines

    pyproject = pathlib.Path(__file__).resolve().parents[1] / "pyproject.toml"
    declared = re.search(r'^version = "([^"]+)"', pyproject.read_text(), re.M).group(1)
    assert sentence_lines.__version__ == declared
