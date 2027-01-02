# aiohttp parse_mimetype

Manual Mojo 1.2 port of the supplied `aiohttp/helpers.py` function after py2mojo exited 1 for decorator review. The runtime uses pure Mojo.

Scope covers printable ASCII MIME strings excluding `|`. Each argument produces one line containing `type|subtype|suffix` followed by zero or more `|key|value` pairs. Empty fields, parameter order, duplicates, first-delimiter partitioning, wildcard expansion and the original simple semicolon splitting are preserved.

Excluded are Unicode normalization, control characters, the Python MimeType and MultiDictProxy interfaces, caching and RFC-aware quoted-string parsing.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` using Jojo's environment. The checker compares each row against the installed aiohttp function and exits unsuccessfully on discrepancies.
