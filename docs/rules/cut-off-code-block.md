# cut-off-code-block (SL003)

{markup}`markdown`

{fix}`no`

```{code-block} text
:caption: Reported as
:class: rule-message

SL003 code block ends before line N without a closing fence, check the indentation or the > marker there
```

## What it does

Reports a fenced code block that ends before its closing fence while more text follows it.
A block ends early when one of its lines is indented less than the list item that holds the block.
In a block quote, a line without the `>` marker ends the block the same way.

## Why

After a block ends early, the parser reads the rest of the file out of step.
The old closing fence opens a new block, so prose after it is read as code, and a later code block can be read as prose.
Reflowing that prose would join lines of code.

The hook leaves the whole file alone, not only the broken block.
Skipping only the broken block would still join the lines of a later block.

The hook does not repair the indentation either.
It would have to guess where the author meant the block to end.

## Example

Line 7 belongs to the code block of item 1, but it is indented less than the item.

````{example}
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
````

[`markdown-it-py`](https://pypi.org/project/markdown-it-py/) 4.3.0, configured as the hook configures it, reads the file like this.

| Lines | Read as | Effect |
| --- | --- | --- |
| 3-6 | code | The block ends before line 7. |
| 7-8 | prose | `Body"` and `fi` would be joined into `Body" fi`. |
| 9-14 | code | The old closing fence opens a new block, which swallows item 2. |
| 15-16 | prose | `make build` and `make test` would be joined, eight lines past the break. |
| 17 | code | The last closing fence opens a block that runs to the end of the file. |

Indent line 7 to the list item's level instead.
Inside the item those three spaces are not part of the code, so the code still reads `Body"`.
The file is then read as intended, and only the prose of item 2 is reflowed.

````{example}
:output:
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
````

In a block quote, add the missing `>` marker instead.

## Exceptions

### A block that runs to the end of the file

A code block without a closing fence that runs to the end of the file is valid Markdown, and is allowed.

````{example}
One. Two.

```bash
echo "no closing fence"
````

Tests:

- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_does_not_end_early_is_allowed[unclosed-at-the-end]`
- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_does_not_end_early_is_allowed[unclosed-then-blank-lines]`
- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_does_not_end_early_is_allowed[empty-unclosed]`

## Known problems

Only fenced code blocks are checked.
An indented code block that is cut short is not reported, and what follows it is reflowed as prose.

## Tests

All of this rule's tests are in [`tests/test_sl003_cut_off_code_block.py`](https://github.com/CodyCBakerPhD/sentence-lines-pre-commit/blob/main/tests/test_sl003_cut_off_code_block.py).

- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_ends_early_is_an_error[list-item]`
- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_ends_early_is_an_error[block-quote-line-without-marker]`
- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_ends_early_is_an_error[after-front-matter]`
- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_does_not_end_early_is_allowed[list-item-indented]`
- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_does_not_end_early_is_allowed[closed-then-prose]`
- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_does_not_end_early_is_allowed[tilde-fence]`
- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_does_not_end_early_is_allowed[longer-closing-fence]`
- {test}`test_sl003_cut_off_code_block.py::test_code_block_that_does_not_end_early_is_allowed[empty]`
- {test}`test_sl003_cut_off_code_block.py::test_broken_file_is_left_alone_and_the_others_are_still_fixed`
- {test}`test_sl003_cut_off_code_block.py::test_broken_file_under_check_is_an_error`
