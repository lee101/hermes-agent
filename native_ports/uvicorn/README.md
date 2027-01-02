# Uvicorn: path with query

Drafted with py2mojo from Uvicorn 0.54.0 `uvicorn/protocols/utils.py`.
The native `get_path_with_query_string` takes a UTF-8 path and ASCII query
string instead of an ASGI scope. It copies safe path runs, percent-encodes
other bytes and preserves the query verbatim. Non-ASCII queries raise.
No server, ASGI handling or Jojo integration. The argv driver excludes NUL.

With Mojo 1.2.0.dev2026100505 on PATH, from this directory:

```sh
mojo build driver.mojo -o /tmp/uvicorn-driver
../../.venv/bin/python check.py /tmp/uvicorn-driver
```
