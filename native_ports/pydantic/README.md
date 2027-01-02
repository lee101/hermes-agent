# Pydantic to_snake

Hand-finished Mojo 1.2 port of the supplied `pydantic/alias_generators.py` function and `py2mojo --function to_snake` draft. A single byte scan implements the four regex boundaries, hyphen replacement and ASCII lowercasing. The runtime uses only Mojo.

Supports 0–65,536 printable ASCII bytes per argument. Rejects Unicode, control characters, DEL and longer inputs. Each argument produces one newline-terminated result. Output is bounded by twice the input length.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py ./driver` using Jojo's environment. The checker compares synthetic examples, exhaustive four-character combinations and a maximum-length input against installed Pydantic.
