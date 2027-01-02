# six.ensure_binary — standalone Mojo port

## Provenance

Derived from the supplied `six.py` implementation of `six.ensure_binary` in the Python `six` compatibility library by Benjamin Peterson (MIT license). Targets the Python 3 behavior and Mojo 1.2 dev syntax.

## Supported subset

- `ensure_binary(String) -> List[UInt8]` returns the UTF-8 bytes of the input without normalization.
- `ensure_binary(List[UInt8]) -> List[UInt8]` preserves every byte, including zero and invalid UTF-8 sequences. The returned list is a copy. Python object identity is outside scope.
- Only the default UTF-8 encoding and strict error behavior for valid Unicode text are covered. Alternate encodings, error handlers, lone surrogates, Python 2 behavior and dynamic type errors are excluded.

## Build and check

Run from the directory containing all four files with Mojo 1.2 dev and Python 3 with `six` already installed.

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The driver accepts `str` followed by one UTF-8 text argument or `bytes` followed by zero or more decimal integers from 0 through 255. It prints one decimal byte per line. Empty output represents an empty byte sequence.

The checker compares the compiled driver with the installed `six.ensure_binary` using Unicode boundary cases, combining characters, empty inputs, embedded binary zeros, malformed UTF-8 and all 256 byte values. Process arguments cannot contain embedded NUL characters, so the driver exercises those through binary mode only. Text arguments require a UTF-8-compatible process environment.

The checker performs no network access or explicit file writes.

Checked against six 1.17.0. See ../notices/six/ for upstream terms. Standalone only.
