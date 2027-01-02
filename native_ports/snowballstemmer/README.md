# Snowball in_grouping standalone port

Source: snowballstemmer, `snowballstemmer/basestemmer.py`, `BaseStemmer.in_grouping`, using the supplied Python implementation and py2mojo draft. Target: Mojo 1.2 dev.

## Scope

ASCII-cursor-membership only. `current` and `s` are ASCII strings. The caller supplies a nonnegative cursor and a limit from zero through the length of `current`. A cursor at or beyond the limit returns false. Otherwise, membership of the current byte in `s` advances the cursor by one and returns true. A miss leaves the cursor unchanged. ASCII makes byte offsets equivalent to Python character offsets.

The port excludes Unicode indexing, negative indexing, arbitrary Python membership containers, invalid bounds, other stemmer methods and package integration. The command-line driver cannot transport embedded NUL bytes.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker requires an installed Python `snowballstemmer` package. It compares the compiled driver's result and resulting cursor against the installed implementation for each case. It performs no downloads or explicit file writes.

Driver arguments are `CURRENT CURSOR LIMIT GROUP`. Output is `MATCH CURSOR`, where `MATCH` is 1 or 0.

Checked against snowballstemmer 3.2.1. See ../notices/snowballstemmer/ for upstream terms. Standalone only.
