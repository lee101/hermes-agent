# pathspec

Manually rewritten from the local py2mojo draft of pathspec 1.1.1
`util.py`. Only `normalize_file` is ported.
Linux default separators and string inputs only. Removes one leading
slash or ./ prefix, not repeated prefixes. No path object conversion,
custom separators, filesystem access or pattern matching.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
The driver uses line-delimited results; omit embedded line breaks.
