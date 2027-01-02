# Pygments: HTML escaping

Drafted with py2mojo from Pygments 2.21.0 `pygments/util.py`. The native
`html_escape` adapts the sibling MarkupSafe single-pass scanner to emit
`&#x27;` and `&quot;` when quote is true (the default). UTF-8 strings only;
no None handling, object coercion, syntax highlighting or Jojo integration.
The argv driver excludes NUL.

With Mojo 1.2.0.dev2026100505 on PATH, from this directory:

```sh
mojo build driver.mojo -o /tmp/pygments-driver
../../.venv/bin/python check.py /tmp/pygments-driver
```
