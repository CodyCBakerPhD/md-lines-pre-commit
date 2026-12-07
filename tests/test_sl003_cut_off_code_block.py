"""SL003 cut-off-code-block: a fenced code block that ends early leaves the file alone."""

import re

import pytest

from sentence_lines import reflow
from sentence_lines.cli import main

pytestmark = pytest.mark.ai_generated

# Line 7 belongs to the code block of item 1 but is indented less than the item, so the block
# ends before it. The old closing fence on line 9 then opens a new block that swallows item 2,
# and the lines of the last block are read as prose.
CUT_OFF = """\
1. Commit:

   ```bash
   if true; then
       git commit -m "Title

Body"
   fi
   ```

2. Then push. It goes
   to the remote.

```
make build
make test
```
"""

# The same file with line 7 indented to the list item's level. Inside the item those three
# spaces are not part of the code, so the code still reads `Body"`.
INDENTED = CUT_OFF.replace('\nBody"\n', '\n   Body"\n')


@pytest.mark.parametrize(
    ("text", "message"),
    [
        pytest.param(CUT_OFF, "line 3: SL003 code block ends before line 7", id="list-item"),
        pytest.param(
            "> ```bash\n> one\ntwo\n> ```\n",
            "line 1: SL003 code block ends before line 3",
            id="block-quote-line-without-marker",
        ),
        pytest.param(
            "---\ntitle: x\n---\n\n- Item:\n\n  ```\n  code\ncut\n  ```\n",
            "line 7: SL003 code block ends before line 9",
            id="after-front-matter",
        ),
    ],
)
def test_code_block_that_ends_early_is_an_error(text, message):
    with pytest.raises(ValueError, match=re.escape(message)):
        reflow(text=text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            INDENTED,
            INDENTED.replace("It goes\n   to the remote.", "It goes to the remote."),
            id="list-item-indented",
        ),
        pytest.param(
            '1. Commit:\n\n   ```bash\n   git commit -m "Title\n\n   Body"\n   ```\n\nAfter.\n',
            '1. Commit:\n\n   ```bash\n   git commit -m "Title\n\n   Body"\n   ```\n\nAfter.\n',
            id="closed-then-prose",
        ),
        pytest.param(
            "One. Two.\n\n```bash\nOne. Two.\n",
            "One.\nTwo.\n\n```bash\nOne. Two.\n",
            id="unclosed-at-the-end",
        ),
        pytest.param(
            "One. Two.\n\n```bash\nOne. Two.\n\n\n",
            "One.\nTwo.\n\n```bash\nOne. Two.\n\n\n",
            id="unclosed-then-blank-lines",
        ),
        pytest.param(
            "~~~\nOne. Two.\n~~~\n\nOne. Two.\n",
            "~~~\nOne. Two.\n~~~\n\nOne.\nTwo.\n",
            id="tilde-fence",
        ),
        pytest.param(
            "```\nOne. Two.\n`````\n\nOne. Two.\n",
            "```\nOne. Two.\n`````\n\nOne.\nTwo.\n",
            id="longer-closing-fence",
        ),
        pytest.param("```\n```\n\nOne. Two.\n", "```\n```\n\nOne.\nTwo.\n", id="empty"),
        pytest.param("One. Two.\n\n```\n", "One.\nTwo.\n\n```\n", id="empty-unclosed"),
    ],
)
def test_code_block_that_does_not_end_early_is_allowed(text, expected):
    assert reflow(text=text).text == expected


def test_broken_file_is_left_alone_and_the_others_are_still_fixed(tmp_path, capsys):
    broken = tmp_path / "broken.md"
    broken.write_text(CUT_OFF, encoding="utf-8")
    clean = tmp_path / "clean.md"
    clean.write_text("One. Two.\n", encoding="utf-8")
    assert main([str(broken), str(clean)]) == 2
    # Left alone, so the lines of the last code block are never joined.
    assert broken.read_text(encoding="utf-8") == CUT_OFF
    assert clean.read_text(encoding="utf-8") == "One.\nTwo.\n"
    assert f"{broken}:3: SL003 code block ends before line 7" in capsys.readouterr().err


def test_broken_file_under_check_is_an_error(tmp_path, capsys):
    broken = tmp_path / "broken.md"
    broken.write_text(CUT_OFF, encoding="utf-8")
    assert main(["--check", str(broken)]) == 2
    assert broken.read_text(encoding="utf-8") == CUT_OFF
    assert f"{broken}:3: SL003 code block ends before line 7" in capsys.readouterr().err
