# Jojo: incremental native Mojo port of Hermes

This branch starts at NousResearch/hermes-agent `a3c846e88d`, not the
OpenPaths integration branch or the separate MJJ agent. The launcher uses
the same Hermes profile and configuration as the upstream CLI. Use a
separate Hermes profile if you want isolated sessions. This is a hybrid, not
a standalone Mojo executable. The CLI, provider connections, effectful phase
handlers, tool execution, permissions, persistence and gateway still use Python.

## Run from this checkout

Use a trusted checkout and CPython 3.14. For a fresh environment only:

```sh
python3.14 -m pm.build_env --source . --out .venv --python "$(command -v python3.14)" --group dev --group test
./jojo --version
./jojo --jojo-status
```

The launcher preserves your working directory. Native libraries are optional.
On Linux with Mojo available (tested with 1.1.0.dev2026081105), build it
offline from the checkout before starting a new agent:

```sh
.venv/bin/python -I scripts/jojo_native.py --build
./jojo --jojo-status --require-native
./jojo --help
```

Do not install untrusted shared libraries. No turn runs a compiler or downloads
code. The builder compiles serially and stages all four libraries before
replacing any installed file. Restart to pick up replacements. Move a library
out of its directory and restart to disable it. Status reports available
kernels, not how often a request used them.

## Port boundary

- `agent/jojo_loop`: Mojo selects the next turn phase from the prior phase
  and its outcome. The host retains budget checks, the inner provider retry
  loop and all side effects. An exhaustive comparison of legal phase/event
  pairs rejects stale native graphs before use. The continuation matcher
  uses Unicode code points and a bounded prefix table, not byte offsets.
- `agent/jojo_stream`: ASCII server-sent event framing and partial-event
  detection. Python retains payload decoding and non-ASCII/oversize handling.
- `agent/jojo_compression`: compression thresholds, protected tail budgets
  and per-image size targets after HTTP 413. No image processing is done here.
- `tools/jojo`: batched coverage, relevance and match tier calculations.
  Python still extracts features, handles small/oversized pools and sorts ties.
- Native ASCII camel-case splitting and first-sentence extraction handle
  inputs of 64 characters to 1 MiB. Python handles Unicode, small and larger
  inputs. Stemming remains in Python.
- When the full and names-only listings exceed the budget, Mojo scans
  precomputed group lengths in collapse order instead of rendering the
  catalog for every candidate. Python owns the final text and budget check.
  Listings with unavailable sources keep the original label collision logic.
- A missing or incompatible library falls back to the original Python path.
  Build locally; neither the shared object nor the virtual environment belongs
  in git.

The graph source is `agent/jojo_loop/policy.py`. The generated `policy.mojo`
is checked in so deployment needs no transpiler. After changing the policy,
run `PYTHONPATH=../py2mojo .venv/bin/python agent/jojo_loop/generate.py`
with the companion py2mojo checkout, review the diff and rebuild.

## Check

```sh
HERMES_PYTHON="$PWD/.venv/bin/python" scripts/run_tests.sh -j 1 \
  tests/tools/test_tool_search.py tests/tools/test_tool_search_listing_layout.py \
  tests/tools/test_tool_search_multiquery.py tests/tools/test_deferral_fixes.py \
  tests/tools/test_jojo_catalog.py tests/agent/test_jojo_loop.py \
  tests/agent/test_jojo_stream.py tests/agent/test_jojo_compression.py
```

Check `./jojo --jojo-status --require-native` first: native comparisons skip
without their library. No provider credentials are needed.
