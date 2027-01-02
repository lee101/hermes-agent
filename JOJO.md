# Jojo: native Mojo port of Hermes

> **Standalone Native Mojo Release:** The full zero-Python, zero-Node standalone Mojo executable (1.33 MB binary, 40.4x faster E2E tool-use turns, up to 104.6x faster CLI cold start, 3.6x–7.3x lower RSS, and all 77/77 verified core dependency slices) is open-sourced at **[github.com/lee101/jojo](https://github.com/lee101/jojo)**. Install with:
>
> ```sh
> curl -fsSL https://raw.githubusercontent.com/lee101/jojo/main/scripts/install.sh | bash
> ```

This branch (`jojo` in `lee101/hermes-agent`) starts at NousResearch/hermes-agent `a3c846e88d`, not the
OpenPaths integration branch or the separate MJJ agent. The launcher in this checkout uses
the same Hermes profile and configuration as the upstream CLI. Use a
separate Hermes profile if you want isolated sessions. This branch is the hybrid overlay +
`native_ports/` staging tree (all 77/77 reachable core dependencies verified). The CLI,
provider connections, effectful phase handlers, tool execution, permissions, persistence
and gateway in this branch still use Python; see **[lee101/jojo](https://github.com/lee101/jojo)** for the standalone native Mojo binary.

## Install the Linux x86-64 preview

Use a fresh directory. The archive is an overlay for this revision, **not**
a standalone executable. You still need git, CPython 3.14 and the Hermes
dependencies. The following includes the commits needed for the baseline checks.

```sh
git clone --branch jojo-v0.5.0 --depth 8 --single-branch https://github.com/lee101/hermes-agent.git jojo
cd jojo
release=https://github.com/lee101/hermes-agent/releases/download/jojo-v0.5.0
archive=$(mktemp)
curl -fL "$release/jojo-linux-x86_64.tar.gz" -o "$archive" &&
  echo "9dbc521bf9d9834d8fef80961a0a95bbce8736e2b1c2f55fc3f9281fb3e81e9a  $archive" | sha256sum -c - &&
  tar -xzf "$archive" && sha256sum -c SHA256SUMS
```

## Run from this checkout

Use a trusted checkout and CPython 3.14. For a fresh environment only:

```sh
python3.14 -m pm.build_env --source . --out .venv --python "$(command -v python3.14)" --group dev --group test
./jojo --version
./jojo --jojo-status
```

Run `./jojo` for an interactive session or `./jojo --help` for commands.
Except for the reserved `--jojo-status` and `--jojo-native` switches, Jojo replaces its process with
the exact installed `.venv/bin/hermes` command, preserving arguments, working
directory and exit status. Both entry points in this checkout can use the
extensions. The repository's original `hermes` launcher is also unchanged.
See the [file-reading walkthrough](visualbench/README.md) for an offline example.

For a Python-free, read-only log tail in a source checkout, build the
[native CLI slice](native_ports/README.md) and run
`./jojo --jojo-native logs errors -n 2`. Without HERMES_HOME this uses
the default home and its saved profile. Set HERMES_HOME to a normalized
absolute directory to pin that directory instead.
This opt-in mode never falls back to Hermes. It cannot run chat.

To reconstruct an assistant response from a synthetic stream, run
`./jojo --jojo-native replay --completion native_ports/cli/completion.sse`.
Add `--http` before `--completion` for a successful HTTP capture. This
prints the first choice, including any reasoning and tool arguments, without
executing tools. EOF can yield a partial response. See the
[standalone source preview](native_ports/cli/SOURCE.md) for build and test limits.

The same binary can replay an offline provider stream:
`./jojo --jojo-native replay native_ports/cli/provider.sse`. Pass multiple
files in capture order to join byte fragments before parsing. The example
prints two JSON events, including HTTP 429. See the native CLI build
instructions above for the scanner and sibling Mojo JSON include paths and input limits.
To inspect the provider error decision, run
`./jojo --jojo-native replay --finish-reason error native_ports/cli/provider.sse`.
This returns status 429 and its error body. Replace `error` with `stop` for
`null`. Replay does not contact a provider or retry a request.
For a captured retryable 429, run
`./jojo --jojo-native replay --finish-reason error --retry-headers native_ports/cli/provider.headers native_ports/cli/provider.sse`.
This prints the 37-second wait without sleeping. Use synthetic header fields
only. Numeric cooldowns are supported; adaptive backoff is not.

For a complete synthetic HTTP/1.1 capture, run
`./jojo --jojo-native replay --http --finish-reason error --retry native_ports/cli/provider.http`.
This gives the same 37-second wait. Omit `--finish-reason error --retry` to
inspect HTTP status and SSE events. The [framing limits](native_ports/README.md)
require Content-Length or plain chunked transfer and uncompressed data.

To print a synthetic streaming POST without sending it, run
`./jojo --jojo-native request chat.invalid 443 /v1/chat/completions offline hello`.
Use only synthetic inputs: command-line arguments and the raw request are
visible. This [offline profile](native_ports/README.md) supplies no
credentials and opens no connection. For ordered text messages, run
`./jojo --jojo-native request --messages chat.invalid 443 /v1/chat/completions offline system rules user hello assistant hi user next`.
Supply 1-64 role/text pairs totaling at most 65536 bytes of text.
To omit usage on the initial request, try
`./jojo --jojo-native request --model-overrides native_ports/cli/no-usage.json chat.invalid 443 /v1/chat/completions offline x`.
The optional file is a synthetic JSON model_overrides section for the
custom route, not a live config. It also works with `--messages`.
Append `--after-rejection native_ports/cli/rejected.http` to print the
replacement POST after a synthetic pre-delta 422 rejecting stream options.
Streaming stays enabled; the usage extension is omitted.

For interactive submitted-message previews, the [optional Rich escape
kernel](native_ports/README.md) is a separate local build. Run
`JOJO_NATIVE_MARKUP=1 ./jojo` after building it. The kernel accelerates
long inputs in local checks but adds overhead for short prompts. Unset the
variable to use Rich alone. Neither the renderer nor chat is Python-free.

The [optional dotenv kernels](native_ports/python-dotenv/README.md) parse file bindings
(`bindings_v1.so`) independently of placeholder scanning, lookup precedence
and ordered references for non-live loads (`variables_v1.so`).
Installing either library opts in the whole checkout. Remove it from
`hermes_cli/jojo_dotenv/` and restart to disable it. Python still owns file
decoding, warnings, profile isolation, dictionary access and live-key policy.

The optional [packaging kernel](native_ports/packaging/README.md) normalizes
ASCII names for cycle detection in plugin extras. Remove
`hermes_cli/jojo_packaging/name_v1.so` and restart to restore Python-only
normalization. The Python packaging dependency remains required.

The [optional Starlette kernel](native_ports/starlette/README.md) checks the
ASGI mount prefix for dashboard plugin HTTP and WebSocket paths. It does
not replace routing or authentication. The adapter was slower than Python
on a short path; leave it uninstalled for normal use. Remove
`hermes_cli/jojo_starlette/route_v1.so` and restart to disable it.

### Optional source build instead of the overlay

On Linux with Mojo available (tested with 1.1.0.dev2026081105), build
offline from the checkout before starting a new agent:

```sh
.venv/bin/python -I scripts/jojo_native.py --build
./jojo --jojo-status --require-native
./jojo --help
```

To reproduce the portable archive instead of a host build, put Mojo,
patchelf and GNU binutils on PATH and use
`.venv/bin/python -I scripts/jojo_native.py --package /tmp/jojo-linux-x86_64.tar.gz`.
The packager targets baseline x86-64, strips local loader paths and rejects
external ELF dependencies. Two runs on the build host produced identical
bytes; other toolchains may produce different bytes.

Do not install untrusted shared libraries. No turn runs a compiler or downloads
code. The builder compiles serially and stages all five libraries before
replacing any installed file. Restart to pick up replacements. Move a library
out of its directory and restart to disable it. Status reports available
kernels, not how often a request used them.

## Mash in the local terminal (jojo branch, after v0.5.0)

See [JOJO_MASH.md](JOJO_MASH.md) for the opt-in native pipeline executor,
supported Bash subset, session behavior and paired local timings.

## MojoSub in execute_code (jojo branch, after v0.5.0)

Use the current source checkout, not just the v0.5.0 overlay. On Linux with
a trusted local Mojo installation (tested with 1.1.0.dev2026081105):

```sh
JOJO_MOJO=/absolute/path/to/bin/mojo ./jojo
```

This adds guidance to the existing local project-mode Python tool, not a
new tool or a bypass for approvals. Strict and remote kernels don't stage
MojoSub. Without this setting Jojo uses the usual Python tool. With it,
the staged package takes precedence over a project package named mojosub.

Example for the agent to run in one execute_code cell:

```python
from mojosub import jit

@jit
def squares(n: int) -> int:
    total = 0
    for i in range(n):
        total += i * i
    return total

print(squares(100000), squares(100001))
```

Later in the same conversation, run `print(squares(100002), squares.stats)`.
Reuse the function rather than regenerating it. Ordinary Python is faster
for one-off work. After two calls or 10 ms of Python work, the default JIT
tries a background build. Python keeps answering while it builds. The
first native trial compares against Python; unsupported functions, build
failures and unsuccessful trials keep using Python. Check `mojo_calls`,
not just `compiles`, to see actual native use.

Use only trusted, pure loops with bounded indices and arithmetic that fits
64 bits. Trials can run a function twice and do not guarantee equivalence
for future inputs. Native code can crash the kernel. The kernel is a separate
process, **not** a security sandbox. No compiler download or shared library
cache is needed. Each kernel has one background build slot, a 16-build
budget, 256 KiB generated-source limit and 60-second build timeout.
Resetting the kernel discards its functions and private build directory.

The bundled MIT implementation in `tools/jojo_mojosub` comes from the
MojoSub 0.1.0 working tree based on 88ab02f, with Jojo-specific toolchain,
cache, scheduling and verification defaults. Run the compiler-backed check
with `JOJO_TEST_MOJO=/absolute/path/to/bin/mojo scripts/run_tests.sh -j 1 tests/tools/test_jojo_mojosub.py`.

## Offline CPU tuning

With the Mojo compiler on PATH, run the comparison in a trusted git checkout:

```sh
.venv/bin/python scripts/jojo_perf.py --tune --report local-timing.json
```

This compiles the pinned v0.1.0 source and the current code with the same
host compiler. It measures Python-to-native calls, not model throughput.
The new terminal scanner has no v0.1 counterpart, so its reference is the
current kernel compiled with WIDTH=1. For catalog, SSE and terminal scans
the tuner tries 8, 16, 32 and 64 byte SIMD widths,
checks outputs at block boundaries, then compares medians in shuffled order.
A candidate needs a 5% improvement in geometric mean time versus the current
default and cannot slow any measured case by more than 20%.

Add `--install` to replace the local libraries after all checks, then restart
the agent and run the checks below. No tuning happens during agent turns.
Host-tuned libraries are not portable. Use the release overlay for deployment.
See [benchmark results and limitations](visualbench/README.md#native-cpu-benchmarks).

## Migration audit

The [dependency wave](native_ports/README.md) tracks standalone Mojo
helpers separately from the loaded extensions. A passing helper does not
remove a runtime dependency or change the audit below.

`--require-native` checks only the current kernels. It does not mean the
agent is standalone. Check dependency blockers offline from the checkout:

```sh
.venv/bin/python -I scripts/jojo_deps.py --json
.venv/bin/python -I scripts/jojo_deps.py --require-complete
```

The second command intentionally exits 1 while blockers remain. The audit
follows installed core metadata (including activated extras), the union of
locked Python runtime branches across platforms, and the pnpm TUI runtime
graph including workspace links and optional edges. These counts overlap;
do not add them. On the Linux CPython 3.14 test environment there were 40
direct and 77 reachable core packages, 326 runtime package versions across
the Python lock, and 62 TUI snapshots across three workspaces. The declared
`neutts` extra for Python <3.14 is outside the locked graph.

The audit does not trace dynamic plugins, system libraries or external tools.
Removing a dependency declaration is not proof of a port: standalone release
also requires clean-host startup without Python or Node and behavior tests
for the CLI, TUI, providers, permissions, tools, gateway and persistence.

## Port boundary

- `hermes_cli/jojo_ui`: classic terminal row counts, panel wrapping and
  whole-word transcript wrapping for long printable ASCII paragraphs.
  Short printable ASCII avoids an FFI call. Mojo scans longer ASCII and
  simple SGR colors; Unicode, unsupported controls and oversized inputs
  retain prompt_toolkit semantics. The separate Ink TUI uses a TypeScript
  fast path, not this library. Rebuild the TUI to update an existing bundle.

- `agent/jojo_loop`: Mojo selects the next turn phase from the prior phase
  and its outcome. The host retains budget checks, the inner provider retry
  loop and all side effects. An exhaustive comparison of legal phase/event
  pairs rejects stale native graphs before use, and keeps the checked graph
  in memory instead of crossing the FFI for each phase. The continuation
  matcher filters candidates using SIMD with one byte per ASCII character
  or four per Unicode code point. It falls back to linear KMP on repetitive
  inputs after a bounded verification budget. Full matches are checked
  before slicing. ASCII KMP reuses encoded bytes rather than expanding
  both strings to wide characters.
- `agent/jojo_stream`: server-sent event framing and partial-event
  detection for ASCII and, with 32-bit wchar, Unicode. Python retains payload
  decoding and handles unsupported or oversized inputs. Short fragments
  (up to 128 characters) use Python line splitting to avoid FFI overhead;
  ambiguous probes still go through Mojo. Larger frames grow their private
  record buffers by observed density, with a hard cap of 8,192 records.
- `agent/jojo_compression`: compression thresholds, protected tail budgets
  and per-image size targets after HTTP 413. No image processing is done here.
- `tools/jojo`: batched coverage, relevance and match tier calculations.
  Python still extracts features, handles small/oversized pools and sorts ties.
- Native ASCII camel-case splitting and first-sentence extraction handle
  inputs of 64 characters to 1 MiB. Python handles Unicode, small and larger
  inputs. Mojo stems lowercase alphanumeric English catalog tokens up to
  1 MiB in a private buffer. Python retains the cache and lazily imports
  Snowball for fallback. See [Snowball license](tools/jojo/SNOWBALL-LICENSE).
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
  tests/agent/test_jojo_stream.py tests/agent/test_jojo_compression.py \
  tests/hermes_cli/test_jojo_ui.py tests/hermes_cli/test_cli_parser_lazy_imports.py \
  tests/hermes_cli/test_jojo_wrap.py tests/scripts/test_jojo_deps.py
```

Check `./jojo --jojo-status --require-native` first: native comparisons skip
without their library. No provider credentials are needed.
