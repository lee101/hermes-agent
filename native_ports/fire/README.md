# SeparateFlagArgs

Standalone Mojo 1.2 dev port of Google Python Fire's `SeparateFlagArgs` from `fire/parser.py`, based on the supplied Python source and py2mojo draft. Upstream Python Fire is distributed under Apache-2.0.

## Scope

Accepts a list of strings and returns two lists in Fire-argument, flag-argument order. Only the final standalone `--` separates the lists. Earlier separators remain in the first list. Without a separator, every argument belongs to the first list. Empty strings, duplicates, and argument order are preserved.

The port copies strings into fresh lists. Python's input-list identity in the no-separator case is outside the scope. No flag interpretation, shell tokenization, or Fire integration is included.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The driver accepts arguments directly after the executable name. It prints the two list lengths on separate lines, then each Fire argument followed by each flag argument, one newline appended per argument. This is a comparison protocol, not an escaped serialization format.

The checker requires the actual installed Python `fire` package. It compares subprocess stdout byte-for-byte against output derived from `fire.parser.SeparateFlagArgs`, including repeated separators, empty arguments, Unicode, embedded newlines, and exhaustive short combinations. It performs no installation, network access, or file writes. The CLI subset assumes UTF-8 arguments representable by the host process argument vector.

Checked against fire 0.7.1. See ../notices/fire/ for upstream terms. Standalone only.
