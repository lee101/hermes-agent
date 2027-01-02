# Tomli-W: key formatting

Drafted with py2mojo from Tomli-W 1.2.0 `tomli_w/_writer.py`. The native
`format_key_part` scans for bare ASCII keys before escaping quoted keys,
including compact control escapes and literal tabs. UTF-8 strings only;
no non-string validation, multiline values or table serialization. The
argv driver cannot transport NUL. Not integrated into Jojo yet.

With Mojo 1.2.0.dev2026100505 on PATH, from this directory:

```sh
mojo build driver.mojo -o /tmp/tomli-w-driver
../../.venv/bin/python check.py /tmp/tomli-w-driver
```
