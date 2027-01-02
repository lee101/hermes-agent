# urllib3

Manually rewritten from the local py2mojo draft of urllib3 2.8.0
`util/url.py`. Only `_remove_path_dot_segments` is ported. It keeps indices
into borrowed path segments and builds the result without inserting at the
front. The helper accepts a path, not a full URL. It does not decode
percent escapes, process requests or validate filesystem paths.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
The test driver prints one line per argument; omit embedded line breaks.
