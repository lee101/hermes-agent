# Pillow getmodebands

Bounded Mojo 1.2 port of `PIL/Image.py:getmodebands`, based on the supplied original and py2mojo draft. Replaces `len(ImageMode.getmode(mode).bands)` with explicit band counts for the 20 mode names listed in `port.mojo`.

Matching is case-sensitive. Unrecognized names raise a Mojo error, serialized as `KeyError` by the driver. Excludes other Pillow aliases, deprecated modes, non-string inputs and Python exception payloads. Runtime is pure Mojo.

Build with `mojo build driver.mojo -o driver`. Run `.venv/bin/python -I check.py /path/to/driver` to compare the compiled driver against installed `PIL.Image.getmodebands` on supported modes and invalid names.

