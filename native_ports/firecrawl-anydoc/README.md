# Jojo standalone parse-mode validation

Source: `firecrawl-anydoc`, `anydoc/__init__.py`, `_check_parse_mode`.

Scope: `valid-modes-auto-fast-ocr-only-compare-validity`.

The Mojo 1.2 dev port accepts exactly `auto`, `fast`, and `ocr` using case-sensitive string equality. It returns a Boolean representing whether the original Python function accepts the input. Python exception construction, error messages, type introspection, and document parsing are outside this subset.

The driver accepts one string argument and prints `1` for valid or `0` for invalid. The differential checker calls the installed `firecrawl-anydoc` implementation directly and compares acceptance on valid inputs and edge cases. Inputs containing embedded NUL characters are outside the command-line transport scope.

## Build and compare

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker requires an existing installation of `firecrawl-anydoc`. It performs no network requests or explicit file writes.

Checked against firecrawl-anydoc 0.2.5. See ../notices/firecrawl-anydoc/ for upstream license information. Standalone only.
