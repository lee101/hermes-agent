# IDNA hyphen validation

Bounded Mojo 1.2 port of `idna/core.py` function `check_hyphen_ok`, based on the supplied Python source and py2mojo draft (exit 0).

The pure Mojo driver accepts one UTF-8 label per argument and prints one result per label. `True` represents success. `hyphen_3_4` and `hyphen_start_end` represent the original IDNAError codes, preserving check precedence. Positions count Unicode code points. Only ASCII hyphens trigger restrictions.

Scope excludes Python exception objects and messages, embedded NUL arguments, malformed UTF-8, and all other IDNA validation or normalization.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` using Jojo's environment with the matching idna version installed. The checker compares each result against the installed function and exits unsuccessfully on discrepancies.
