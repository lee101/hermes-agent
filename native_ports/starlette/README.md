# starlette

Manually rewritten from the local py2mojo draft of starlette 1.10.0
`_utils.py`. Only `get_route_path` is ported.
Takes path and root_path string pairs instead of ASGI scopes. Supply an
empty root when absent. A matching UTF-8 prefix is only stripped at a slash
boundary or an exact match. No ASGI server or routing logic.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
The driver uses line-delimited results; omit embedded line breaks.

## Optional dashboard integration

From the trusted Jojo checkout on Linux, with Mojo 1.2.0.dev2026100505
on PATH, install before starting a new process:

```sh
python3 ../monitoring/run_agent.py timeout 90 mojo build --emit shared-lib native_ports/starlette/port.mojo -o hermes_cli/jojo_starlette/route_v1.so.new &&
  mv hermes_cli/jojo_starlette/route_v1.so.new hermes_cli/jojo_starlette/route_v1.so
HERMES_PYTHON=$PWD/.venv/bin/python python3 ../monitoring/run_agent.py timeout 180 scripts/run_tests.sh -j 1 --file-retries 0 tests/hermes_cli/test_{jojo_starlette,plugin_api_consent_gate,plugin_secondary_profile_host,plugin_ws_tickets,plugin_native_ws_scope}.py
```

The driver and library share a length-delimited UTF-8 prefix check. Only
the decoded ASGI path and mount prefix reach Mojo, not headers, tickets,
query parameters or raw URL bytes. No decoding or slash normalization
is performed. The adapter slices the original Python string by the root's
character count, not its byte length. An empty mount is a Python no-op.
Starlette handles missing or unloadable libraries, other versions, non-dict
scopes, non-string fields, surrogate text, fields over 65,536 characters
or a rejected ABI call. Remove `hermes_cli/jojo_starlette/route_v1.so`
and restart to disable the kernel. This does not patch Starlette itself.
