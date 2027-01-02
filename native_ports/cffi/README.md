# Jojo standalone conversion — CFFI byte formatting

## Provenance

Port of `format_four_bytes` from CFFI's `cffi/cffi_opcode.py`, using the supplied Python original and py2mojo draft. The Mojo implementation replaces Python percent formatting with explicit hexadecimal digit lookup.

## Scope

`format_four_bytes(num: Int) -> String` formats the low 32 bits as four consecutive literal `\xHH` escapes, most significant byte first, with uppercase hexadecimal digits and leading zeros. For example, `0x0102ABFF` produces `\x01\x02\xAB\xFF`. Negative inputs retain their low 32 bits. Inputs are limited to Mojo's native signed `Int` range. Python arbitrary-precision integers and other CFFI functionality are outside scope.

## Build and check

Target the pinned Mojo 1.2 development toolchain on a 64-bit host.

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The driver accepts decimal integer arguments and prints one result per argument. The checker requires an existing Python installation of `cffi` and compares the compiled driver's output against `cffi.cffi_opcode.format_four_bytes` across byte boundaries, signed extremes, negative values, and values exceeding 32 bits. It performs no downloads or file writes.

Checked against cffi 2.1.1. See ../notices/cffi/ for upstream terms. Standalone only.
