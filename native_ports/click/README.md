# Click: strip_ansi

Drafted from Click 8.5.1 `click/_compat.py` via py2mojo `--function strip_ansi`.
Replaced the Python regex with a single-pass Mojo byte scanner. Only complete
CSI matches of Click's pattern are removed. This is not a terminal sanitizer,
the rest of Click, or connected to the Jojo CLI.

Build `mojo build driver.mojo -o /tmp/check-click` and run
`../../.venv/bin/python check.py /tmp/check-click`. The driver takes UTF-8
arguments (no embedded NUL) and appends a newline after each result.
