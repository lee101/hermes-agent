# packaging

Manually rewritten from the local py2mojo draft of packaging 26.4
`utils.py`. This is only `canonicalize_name(validate=False)` for ASCII
inputs. One pass lowercases A-Z and collapses runs of dots, underscores
and hyphens, including leading and trailing runs. Non-ASCII names raise
instead of silently approximating Python Unicode lowercasing.

Build `driver.mojo` and run `../../.venv/bin/python check.py /path/to/driver`.
The test driver prints one line per argument; use names without line breaks.

For recursive plugin extra checks, from the trusted Jojo root on Linux
with Mojo 1.2.0.dev2026100505:

```sh
python3 ../monitoring/run_agent.py timeout 90 mojo build --emit shared-lib native_ports/packaging/port.mojo -o hermes_cli/jojo_packaging/name_v1.so.new &&
  mv hermes_cli/jojo_packaging/name_v1.so.new hermes_cli/jojo_packaging/name_v1.so
HERMES_PYTHON=$PWD/.venv/bin/python python3 ../monitoring/run_agent.py timeout 145 scripts/run_tests.sh -j 1 --file-retries 0 tests/hermes_cli/test_jojo_packaging.py tests/hermes_cli/test_plugin_dev.py
```

Installation opts in new processes for this checkout. Remove the library
and restart to disable. The adapter falls back to packaging for non-ASCII
names, over 65,536 bytes, missing/unloadable libraries or ABI rejection.
No validation or marker parsing is delegated to Mojo.
