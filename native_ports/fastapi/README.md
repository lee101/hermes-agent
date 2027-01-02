# FastAPI: body eligibility

Drafted with py2mojo from FastAPI 0.133.1 `fastapi/utils.py`. The native
`is_body_allowed_for_status_code` uses direct comparisons for machine
integers. It does not accept strings, OpenAPI patterns or None. This is
not a response implementation and is not wired into Jojo.

With Mojo 1.2.0.dev2026100505 on PATH, from this directory:

```sh
mojo build driver.mojo -o /tmp/fastapi-driver
../../.venv/bin/python check.py /tmp/fastapi-driver
```
