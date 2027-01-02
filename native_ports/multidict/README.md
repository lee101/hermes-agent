# estimate_log2_keysize

Bounded Mojo 1.2 port of `multidict/_multidict_py.py` using the supplied original function and py2mojo draft (exit 0). The port preserves integer scaling and the minimum-size mask, then counts bits by shifting.

Supports decimal integers from 0 through 1,000,000,000 on 64-bit targets. Excludes negative inputs, arbitrary-precision arithmetic, non-integer inputs and other multidict functionality. The driver validates the range and prints one result per argument. Runtime is pure Mojo.

Build and check serially from this directory.

```sh
mojo build driver.mojo -o driver
/path/to/jojo/.venv/bin/python -I check.py ./driver
```

The checker compares compiled output with the installed Python function across small values, bit-length transitions and the upper bound. Mismatches and driver failures exit nonzero.
