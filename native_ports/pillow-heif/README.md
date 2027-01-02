# pillow-heif `_crop` standalone port

Source is the supplied Python implementation of `_crop` in pillow-heif's `pillow_heif/as_plugin.py`. The Mojo implementation targets Mojo 1.2 dev.

## Scope

Each transformation has a string tag and a list of signed Mojo `Int` values. A `clap` record requires at least four values. Other tags may have any number of values.

Keep a `clap` record when either of its first two values is nonzero or either of its next two values is at least 64. Return its entire integer payload, preserving additional values, input order and duplicates. The Mojo result uses nested lists in place of Python's list of tuple slices.

Malformed records, arbitrary-precision integers, noninteger payloads, image decoding and plugin integration are outside this subset.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker uses the installed `pillow_heif.as_plugin._crop` as its reference and compares each case with the compiled driver's output. It requires an existing pillow-heif installation.

## Driver protocol

Pass each record as a tag, its payload length and that many decimal integers. Repeat for additional records. No arguments represents empty input.

```sh
./driver clap 4 0 0 63 63 irot 1 90 clap 4 0 0 64 0
```

Output contains one integer per line, beginning with the number of retained records. Each retained record contributes its payload length followed by all payload values.

Checked against pillow-heif 1.9.0. See ../notices/pillow-heif/ for upstream license information. Standalone only.
