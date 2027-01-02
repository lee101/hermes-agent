# within_delta — signed microseconds

Standalone Mojo conversion of `python-dateutil`, `dateutil/utils.py`, `within_delta`, based on the supplied Python source.

## Scope

`within_delta(dt1: Int, dt2: Int, delta: Int) -> Bool` accepts two signed integer microsecond offsets from a common origin and a signed integer microsecond tolerance. It returns true exactly when `abs(dt1 - dt2) <= abs(delta)`. Both boundaries are inclusive. Negative tolerances have the same meaning as positive tolerances of equal magnitude.

Arithmetic widens to `Int128` before subtraction and negation to accommodate the full signed 64-bit input range on 64-bit targets, including the minimum signed integer.

The caller supplies normalized microseconds. Python datetime objects, timezone handling, calendar conversion, floating-point values and arbitrary-precision inputs are outside this subset.

## Build and check

Using the pinned Mojo 1.2 dev toolchain from the directory containing these files:

```sh
mojo build driver.mojo -o driver
./driver 10 7 -3
python check.py ./driver
```

The driver accepts three decimal integers and prints `1` for true or `0` for false. The example prints `1`.

The checker requires an installed `python-dateutil`. It compares the compiled driver against the installed `dateutil.utils.within_delta` using datetime operands where representable and timedelta operands for offsets outside Python's datetime range. It covers zero tolerance, signed inputs, inclusive boundaries, one-microsecond differences, day boundaries and signed 64-bit extremes. It performs no downloads or explicit file writes.

Checked against python-dateutil 2.9.0.post0. See ../notices/python-dateutil/ for upstream terms. Standalone only.

## Generated variant

From Jojo, run `.venv/bin/python -I native_ports/wave.py --draft "$scratch" --specialize python-dateutil`
with an empty scratch directory and the local py2mojo fork on PATH.
Unlike the handwritten port, the generated function accepts Int128 directly.
`native_ports/check_generated.py` builds the unchanged emission in isolation
and widens signed 64-bit inputs in the driver. Both variants use the same
125 small triples and 28 ordinary/boundary checks. Neither promises safety
for arbitrary Int128 inputs.
