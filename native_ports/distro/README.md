# Standalone LSB release line parser

Port of `distro/distro.py`, `LinuxDistribution._parse_lsb_release_content`, based on the supplied Python original and py2mojo draft. Targets the pinned Mojo 1.2 dev toolchain.

## Scope

Accepts one ASCII string representing a single LSB release output line, optionally surrounded by LF characters. Removes surrounding LF characters, splits at the first colon, replaces literal key spaces with underscores, lowercases ASCII key letters, and strips Python ASCII whitespace from the value. Preserves empty keys, empty values, additional colons, and other key whitespace.

The Mojo function returns an empty `List[String]` for a missing colon or `[key, value]` for one dictionary entry. The driver accepts one positional argument and prints the field count followed by each field on its own line. Embedded line feeds, NUL in command-line arguments, Unicode semantics, iterable aggregation, and duplicate-key handling are outside scope. ASCII input is a caller precondition.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker requires the installed Python `distro` package and compares the compiled driver's raw output against the actual Python static method. It performs no network access or explicit file writes.

Checked against distro 1.9.0. See ../notices/distro/ for upstream terms. Standalone only.
