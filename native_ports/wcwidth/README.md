# Bounded wcwidth strip_sequences port

Pure Mojo 1.2 implementation derived from `wcwidth/escape_sequences.py` and a py2mojo draft. The scanner replaces the Python regex dependency for SGR CSI sequences matching `ESC \[ [0-9;]* m` (spaces added for readability). At EOF an incomplete SGR loses ESC [ but retains any digits and semicolons, as in wcwidth 0.9.6.

Excluded are other CSI commands, colon-form parameters, OSC including OSC 66, other escape families, and C1 controls. The argv driver accepts NUL-free strings and prints one result per argument.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` using Jojo's environment. The checker compares synthetic inputs against the installed `wcwidth.escape_sequences.strip_sequences` and exits on mismatches or driver failures.
