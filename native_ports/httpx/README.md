# httpx

Manually rewritten from the local py2mojo draft of httpx 0.28.1
`_urlparse.py`. Only `normalize_path` is ported.
Adapts the native urllib3 segment-index stack, but retains a sole leading
empty segment on parent traversal and does not insert trailing slashes.
No URL decoding, request handling or full URL parsing.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
The driver uses line-delimited results; omit embedded line breaks.
