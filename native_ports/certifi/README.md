# certifi

Native Mojo CA certificate bundle discovery and PEM block counter for certifi 2026.11.20.
Validates `-----BEGIN CERTIFICATE-----` / `-----END CERTIFICATE-----` blocks and
discovers Linux/macOS system CA bundles without bundling Python resources.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
