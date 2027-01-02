# MarkupSafe: HTML escaping

Drafted with py2mojo from MarkupSafe 3.0.4 `markupsafe/_native.py`,
then rewritten as a single codepoint pass instead of five replacements.
Only `_escape_inner` on UTF-8 strings is covered, not object conversion,
`__html__`, or `Markup`. The argv test driver cannot transport NUL.
This is a standalone candidate, not wired into Jojo.

With Mojo 1.2.0.dev2026100505 on PATH, from this directory:

```sh
mojo build driver.mojo -o /tmp/markupsafe-driver
../../.venv/bin/python check.py /tmp/markupsafe-driver
```
