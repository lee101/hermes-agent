# browser-harness words

Standalone Mojo 1.2 dev conversion of `words` from `browser_harness/video.py` in browser-harness. The Python source counts matches of `\S+` in `str(value or '')`.

## Scope

`words(value: String) -> Int` counts maximal runs of non-whitespace bytes in ASCII strings. Python's ASCII whitespace consists of byte values 9–13 and 28–32 inclusive. Empty and whitespace-only strings return zero.

The port assumes ASCII input. Unicode whitespace recognition, arbitrary Python objects, truthiness conversion and string coercion are outside scope. The driver accepts one string per argument and prints one count per line. Process arguments cannot contain NUL, although the counting function treats it as a non-whitespace byte.

## Build and compare

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker imports the installed `browser_harness.video.words` as its reference and compares the compiled driver's output against it, including every non-NUL ASCII byte between two letters. It requires browser-harness to be installed locally. No browser session or network access is required.

Checked against browser-harness 0.1.16. See ../notices/browser-harness/ for upstream license information. Standalone only.
