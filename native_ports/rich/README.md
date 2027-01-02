# Rich: markup.escape

Drafted from Rich 14.3.4 `rich/markup.py` via py2mojo `--function escape`.
The Mojo byte scanner replaces the default Python regex and preserves Rich's
trailing-backslash rule. The opt-in Jojo submitted-message preview uses
the same scanner through `jojo_markup_escape_v1`. The caller supplies
separate UTF-8 input and output buffers, explicit byte length (at most
1 MiB) and at least twice that capacity for output. The result is a byte
count or -1. No custom substitution callbacks or rendering.

Build `mojo build driver.mojo -o /tmp/check-rich` and run
`../../.venv/bin/python check.py /tmp/check-rich`. One result per argument,
each followed by a newline.
