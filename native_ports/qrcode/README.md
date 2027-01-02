# QR format-bit encoding

Standalone Mojo 1.2 dev port of `BCH_type_info` from Python's `qrcode/util.py`, based on the supplied original and py2mojo draft.

The function accepts five-bit QR format data (0 through 31) and returns the masked 15-bit format integer. It uses generator `0x537` and mask `0x5412`. Fixed-position polynomial division replaces the original `BCH_digit` calls because the input width is bounded.

Out-of-range inputs raise an error. The original Python function's behavior outside the QR format domain is excluded. QR matrix placement, version information, payload encoding and rendering are outside scope.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The driver accepts one decimal integer and prints the result in decimal. The checker requires the installed Python `qrcode` package and compares the compiled driver against its actual `BCH_type_info` implementation for all 32 valid inputs, including both boundaries. It separately checks rejection of negative, oversized and malformed inputs. It performs no network requests or explicit file writes.

Checked against qrcode 7.4.2. See ../notices/qrcode/ for upstream terms. Standalone only.
