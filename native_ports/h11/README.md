# h11 get_comma_header

Bounded Mojo 1.2 port of `h11/_headers.py:get_comma_header`, based on the supplied original and py2mojo draft (reported exit 0). The runtime is pure Mojo.

`headers` is an even-length list of alternating normalized names and raw values. The unused original spelling from `_full_items` is omitted. Inputs are printable ASCII plus horizontal tabs. Name matching is exact, with lowercase names expected. Matching values are lowercased, split on every comma, trimmed and filtered for nonempty tokens. Order and duplicates are preserved, including h11's naive splitting inside quotes.

Excludes arbitrary binary bytes, multiline values, header validation and construction, and quote-aware parsing.

The driver accepts `driver name [header value ...]` and prints one token per line. Run `.venv/bin/python -I check.py /path/to/driver` to compare compiled output against the installed h11 function. The checker exits unsuccessfully on mismatches or driver failures.
