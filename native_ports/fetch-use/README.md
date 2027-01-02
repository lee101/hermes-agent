# fetch-use method validation

Standalone Mojo 1.2 dev conversion of `_validate_method` from `fetch_use/client.py` in the Python `fetch-use` package, based on the supplied original implementation and py2mojo draft.

## Scope

ASCII lowercase letters are converted to uppercase. The accepted methods are `GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`, and `OPTIONS`. Matching is exact after normalization. Whitespace is preserved and invalid methods raise Mojo `Error`.

Python Unicode case mapping and the exact Python `ValueError` message are outside this subset. There is no HTTP client or network integration.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker requires the installed Python `fetch-use` package. It compares the compiled driver's output against the actual `_validate_method` function for valid methods, mixed case, whitespace, punctuation, unsupported methods, empty input, and long input. Each driver argument produces one line containing the normalized method or `INVALID`. The checker exits unsuccessfully on a mismatch or driver failure and performs no network requests or file writes.

Checked against fetch-use 0.4.0. See ../notices/fetch-use/ for upstream license information. Standalone only.
