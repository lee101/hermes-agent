# Jojo: Hermes with optional native Mojo catalog processing

This branch starts at NousResearch/hermes-agent `a3c846e88d`, not the
OpenPaths integration branch or the separate MJJ agent. The launcher uses
the same Hermes profile and configuration as the upstream CLI. Use a
separate Hermes profile if you want isolated sessions. This is a hybrid:
the CLI, provider calls, agent loop, tools and permission checks remain Python.

## Run from this checkout

Use a trusted checkout and CPython 3.14. For a fresh environment only:

```sh
python3.14 -m pm.build_env --source . --out .venv --python "$(command -v python3.14)" --group dev --group test
./jojo --version
./jojo --jojo-status
```

The launcher preserves your working directory. The native library is optional.
On Linux with Mojo available (tested with 1.1.0.dev2026081105), build it
offline from the checkout before starting a new agent:

```sh
mojo build --emit shared-lib tools/jojo/catalog.mojo -o tools/jojo/catalog.next.so &&
  mv tools/jojo/catalog.next.so tools/jojo/catalog_v1.so
./jojo --jojo-status
./jojo --help
```

Do not install untrusted shared libraries. No turn runs a compiler or downloads
code. Move the shared library out of the directory and restart to disable it.

## Port boundary

- Native ASCII camel-case splitting and first-sentence extraction handle
  inputs of 64 characters to 1 MiB. Python handles Unicode, small and larger
  inputs. Stemming and ranking are unchanged.
- When the full and names-only listings exceed the budget, Mojo scans
  precomputed group lengths in collapse order instead of rendering the
  catalog for every candidate. Python owns the final text and budget check.
  Listings with unavailable sources keep the original label collision logic.
- A missing or incompatible library falls back to the original Python path.
  Build locally; neither the shared object nor the virtual environment belongs
  in git.

## Check

```sh
HERMES_PYTHON="$PWD/.venv/bin/python" scripts/run_tests.sh -j 1 \
  tests/tools/test_tool_search.py tests/tools/test_tool_search_listing_layout.py \
  tests/tools/test_tool_search_multiquery.py tests/tools/test_deferral_fixes.py \
  tests/tools/test_jojo_catalog.py
```

Check `./jojo --jojo-status` first: native comparisons skip without the library.
The tests compare generated ASCII cases and catalog layouts across token
budgets against the Python implementation. No provider credentials are needed.
