# Bounded BOM identification

Manual Mojo 1.2 conversion of `charset_normalizer/utils.py::identify_sig_or_bom`, based on the supplied original and py2mojo draft. The dynamic mark table is specialized to UTF-8 and both byte orders of UTF-16 and UTF-32. UTF-32 takes precedence over overlapping UTF-16 prefixes.

The pure Mojo function returns the encoding and matched prefix length. An empty encoding and zero length represent no match. The driver extracts the original prefix bytes and emits the encoding followed by decimal bytes, or `-` for no match. Each argument is lowercase hex representing 0–4096 synthetic bytes.

Other signatures, encoding detection, decoding, and Python object semantics are excluded. The matcher examines at most four bytes.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` using the Jojo environment. The checker compares both tuple components against the installed charset-normalizer function, including truncated, overlapping, embedded, and absent marks.
