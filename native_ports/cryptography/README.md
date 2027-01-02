# cryptography

Native Mojo PKCS7 block padding and constant-time unpadding matching
`cryptography.hazmat.primitives.padding.PKCS7` (cryptography 50.0.2).
TLS and symmetric/asymmetric primitives in Jojo additionally use OpenSSL
`libcrypto.so.3` / `libssl.so.3` via `OwnedDLHandle`.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
