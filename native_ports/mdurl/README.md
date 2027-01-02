# mdurl

Manually rewritten from the local py2mojo draft of mdurl 0.1.2
`_encode.py`. This ports only `encode` with the default excluded characters
and `keep_escaped=True`. It scans UTF-8 bytes once and preserves existing
hex escapes. Input must be valid UTF-8; Python-only surrogate code points,
custom exclusions and decoding are outside this port.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
The test driver prints one encoded line per argument.
