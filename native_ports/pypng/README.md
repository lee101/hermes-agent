# pypng bit depth and colour type validation

Bounded Mojo 1.2 port of `png.py`'s `check_bitdepth_colortype`, based on the supplied original and py2mojo draft (reported exit 0).

The pure Mojo function accepts native `Int` pairs and returns an empty string for success or the original `FormatError` message. It preserves validation precedence and the swapped values in the indexed-image diagnostic. The driver emits one `None` or `FormatError: <message>` line per decimal argument pair.

Scope excludes Python coercion, arbitrary-precision integers, exception objects and PNG decoding. Python is used only by the differential checker.

```sh
mojo build driver.mojo -o driver
.venv/bin/python -I check.py ./driver
```

The checker compares 130 synthetic pairs against the installed `png` function, covering all legal combinations, invalid fields and both combination errors. It fails on process errors, output count differences or diagnostic mismatches.

