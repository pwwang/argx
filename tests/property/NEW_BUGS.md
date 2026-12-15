# New bug found while testing current code

## `color=False` does not suppress ANSI styling in `format_usage`

`ArgumentParser.format_help()` propagates `self.color` to the
`ChargedHelpFormatter`, but the inherited `ArgumentParser.format_usage()` does
not. The formatter keeps its class default `color = True`, so usage output is
still bold/underlined even when the parser was created with `color=False`.

Minimal reproducer:

```python
from argx import ArgumentParser

parser = ArgumentParser(prog="x", color=False)
parser.add_argument("--foo")
print("\033" in parser.format_help())   # False
print("\033" in parser.format_usage())  # True
print(repr(parser.format_usage()))
# '\x1b[1m\x1b[4mUsage\x1b[0m\x1b[0m: x [-h] [--foo FOO]\n'
```

Expected: with `color=False`, neither `format_help()` nor `format_usage()`
contains ANSI escape sequences (`"\033" in parser.format_usage()` is `False`).

Actual: `format_usage()` emits `\x1b[1m\x1b[4mUsage\x1b[0m\x1b[0m` because the
formatter's `color` was never synced from `self.color`.
