# psutil usage_percent

Bounded Mojo 1.2 port of `psutil/_common.py::usage_percent`, based on the supplied original and py2mojo draft.

The pure Mojo implementation supports `round_=None` with finite Float64 operands and finite results. It preserves division before multiplication, returns 0.0 for zero totals, and allows negative percentages and values above 100. The driver accepts decimal integer pairs within ±2^53 and prints one result per pair.

Excludes rounding, arbitrary Python numeric types, nonfinite inputs, and Python conversion exceptions. No Python runtime dependency or system metrics collection.

Run `.venv/bin/python -I check.py /path/to/driver` after compilation. The checker compares synthetic cases against the installed psutil function with relative tolerance 1e-12 and fails on mismatches or incorrect result counts.

