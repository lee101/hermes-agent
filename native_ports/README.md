# Jojo runtime migration tracker

## Native completion replay and portable sources: 2027-01-01

`replay [--http] --completion FILE...` feeds SSE data directly into a
Mojo port of the Relay chat collector. It accumulates content, refusals,
reasoning, signed details, usage and interleaved function calls. Each
fragment updates quote, escape and bracket state once; a fresh ID at a
reused index does not by itself split an unfinished call. Plain validated
JSON strings bypass a second tokenizer allocation. No throughput claim.

The [source distribution](cli/SOURCE.md) includes only the offline CLI,
its build inputs, notices and synthetic tests. From the Jojo checkout,
after the native build below, with sibling mojo-ujson at 1b4139a:

```sh
python3 ../monitoring/run_agent.py timeout 60 .venv/bin/python -I native_ports/cli/check.py --completion-only
python3 ../monitoring/run_agent.py timeout 60 .venv/bin/python -I native_ports/cli/source_archive.py jojo-native-source.tar.gz
```

46 synthetic streams x raw SSE and HTTP matched this checkout's
`RelayChatAccumulator` under Landlock; 10 rejection checks and two
launcher checks passed. Two source archives matched byte for byte.
The extracted archive built separately with Mojo 1.2.0.dev2026100805 and
passed the same 92 comparisons against frozen outputs plus 10 rejections.
This does not test live chat, retire a Python dependency, or certify the
full Hermes suite. The 61/77 dependency inventory below is unchanged.

## Reviewed draft signatures: 2026-12-31

Unchanged inventory: **61/77** registered, **7** verified callers,
**54** standalone, **16** unassigned, **0** retired. No active conversion
assignments found. This is generator coverage, not a new Jojo caller.

1. Explicit scalar signatures (implemented): four of six reviewed drafts
   hit missing argument types. Only dateutil has a verified contract here.
   Low cost and reversible: omit `--specialize` for raw output.
2. Helper/global dependencies: qrcode needs BCH_digit and constants;
   fetch-use needs VALID_METHODS and exception handling. Medium cost;
   isolate each module and compare against upstream before enabling.
3. Dynamic arguments and containers: Fire argv, typing-extensions variadics
   and distro Iterable need representation decisions. Higher cost and
   harder to reverse across callers; do not infer these from names.

Raw dateutil had three missing parameter types. An Int header passed
125 small triples but returned true for (INT64_MIN, INT64_MAX, INT64_MAX)
where Python returned false. The reviewed 2.9.0.post0 signature uses
Int128 for signed 64-bit microseconds. Version, module and function must match.
With the local fork and pinned Mojo, `native_ports/check_generated.py`
compiled the unedited specialized draft and passed 153 Python comparisons
(125 small + 28 ordinary/boundary). The separate handwritten
`wave.py --check python-dateutil` also passed 153. Generated Markdown,
markdown-it-py, isLetter and OpenAI checks passed (221/221/260/17).
The extended fork suite passed 88 tests. Across fresh scratch generations,
all 61 raw drafts matched pre-change bytes; enabling specialization changed
only dateutil, leaving 60 unrelated drafts identical.

## py2mojo local declarations: 2026-12-31

**61/77** registered, **7/61** verified callers, **54** standalone,
**16** unassigned, **0** distributions retired. No active conversion
assignments at review. Compiler checks do not count as runtime additions.

| Rank | Impact and evidence | Cost and reversal |
| --- | --- | --- |
| 1. First local declarations (fixed) | The modern visitor handled annotated locals and parameter rebinding, not plain first writes. Reproduced Mojo's implicit declaration error on fetch-use and isolated it on markdown-it-py. | Function-local token edits only. Regenerate scratch drafts; no handwritten ports, legacy fn or numeric backend changes. |
| 2. Missing types | Four of the reported six drafts fail on argument types before checking the body. Distro also needs a supported iterable representation. | Higher semantic risk; supply reviewed per-function signatures rather than guessing dynamic types. Keep specializations separate from raw drafts. |
| 3. Globals and Python operations | fetch-use still needs VALID_METHODS and exception translation; qrcode needs BCH_digit and constants. | Dependency-specific work; isolate helpers and fixtures. Do not substitute package-level success for function parity. |

The fork now checks a whole function before inserting a declaration.
Rebindings and outer names used in branches are not redeclared. A first
write in a branch that escapes its block is left for explicit typing.
Both `wave.py --draft` and `check_generated.py` invoke `--function`.

### Before and after (Mojo 1.2.0.dev2026100505)

- Regenerated all 61 installed-source drafts. Against the previous
  converter, 24 drafts changed by 42 `var` insertions only. The original
  six accounted for nine. Emission is not compilation.
- `mojo build --emit shared-lib` on the six unmodified drafts: **0/6
  before, 0/6 after**. fetch-use 0.4.0 no longer rejects method_upper;
  VALID_METHODS remains unresolved. fire, python-dateutil, qrcode and
  typing-extensions still require argument types. distro still fails on
  Iterable[String].
- The unedited markdown-it-py `rules_inline/html_inline.py:isLetter`
  draft failed on lc before, compiled after, and matched 260 Python
  inputs. The other three generated checks passed 221, 221 and 17 cases.
- Separate bounded probe: annotating only dateutil's within_delta signature
  with three int parameters and a bool result left the same Python body.
  The old draft failed on difference. The new draft compiled with the
  existing driver and matched all 125 ordered triples of microseconds
  from {-11, -1, 0, 1, 11} against Python timedeltas. Not a general
  datetime port or a signed-overflow test.
- Fork suite with PY2MOJO_NATIVE=1 and PY2MOJO_PROJECTS=1: **66 passed**,
  including compiled branch and rebinding checks.

From Jojo with the pinned compiler and local fork on PATH:

```sh
python3 ../monitoring/run_agent.py timeout 120 .venv/bin/python -I native_ports/wave.py --draft "$(mktemp -d)/drafts"
python3 ../monitoring/run_agent.py timeout 200 .venv/bin/python -I native_ports/check_generated.py
```

## Dashboard mount prefixes (prior snapshot): 2026-12-31

**61/77** registered distributions, **7/61** verified caller integrations,
**54** standalone, **16** unassigned (11 direct, 5 transitive), **0**
retired. Four optional in-process integrations (Starlette, packaging,
python-dotenv, Rich) and three offline CLI integrations (HTTPX, httpcore,
websockets). No active conversion assignments. No live chat change.

| Rank | Impact and evidence | Cost and reversal |
| --- | --- | --- |
| 1. Starlette get_route_path | Three direct plugin callers match the pinned 1.10.0 helper. Before dispatch, nine synthetic WebSocket scopes made nine Starlette calls. | Small shared ABI; remove one optional library and restart. Keep admission and routing policies unchanged. |
| 2. py2mojo local declarations | Six of the last twenty drafts contain plain assignments to local names (distro, fire, python-dateutil, qrcode, fetch-use, typing-extensions). A general fix must separate first writes from rebinding and branch-local writes. The fresh Starlette draft first fails on unknown Scope, so adding var alone would not yield a working port. | Medium scope and regression risk; test isolated drafts before changing converter defaults. |
| 3. Another conversion wave | Inventory still has 16 gaps, including native extensions and system interfaces. No ten independent caller-backed conversions identified. | Cheap isolated helpers would not resolve runtime gaps. No worker batch for this single shared route implementation. |

### Verified caller boundary

The [optional Starlette adapter](starlette/README.md) is shared by
`web_server_dashboard._plugin_api_name` (HTTP and WebSocket gates),
`web_server_plugin_profiles.forward_secondary_plugin_request` and
`web_session_sockets._plugin_ws_state`. The reviewed prefix check now
returns a byte offset. Mojo compares the exact mount and slash boundary;
Python extracts fields and slices the original text. Starlette itself
remains installed and handles framework routing.

- **320** standalone matches and **14,641** strict adapter comparisons
  against Starlette (four-part Cartesian probe including NUL, newline,
  composed/decomposed Unicode, repeated slashes and percent text).
- **74 passed** in five files with the library. The focused tests traced
  the actual symbol with adapter fallback forbidden on supported scopes:
  the prefixed HTTP request reached the secondary profile host recorder
  as /ping and the ticketed WebSocket opened the expected profile.
  Unsupported inputs and ABI rejection exercised fallback separately.
- Removed the library, restarted the test process and observed Starlette
  fallback on both workflows: **4 passed** in test_jojo_starlette.py.
- Local best of five 10,000-call runs on /hermes/api/plugins/probe/events:
  2,749 ns via the adapter vs 368 ns directly in Python. Coverage only;
  slower on this short path, not a server throughput measurement.

## Ordered dotenv references and ten conversions (prior snapshot): 2026-12-31

**61/77** registered distributions, **6/61** with verified callers,
**55** standalone only, **16** unassigned (11 direct and 5 transitive,
listed by `wave.py --inventory`), **0** retired. No active wave assignments.
The new order planner extends an existing caller, not a seventh integration.
Live provider calls are still Python.

| Rank | Impact and evidence | Cost and reversal |
| --- | --- | --- |
| 1. Ordinary ordered resolution | Startup user/project and routed layers share the resolver. With the previous scanner and lookup installed, a five-line probe still passed the earlier-value Python dict to every expansion. | Bounded index plan, no environment values in its ABI. Remove variables_v1.so or restore the prior build. |
| 2. Live profile state | The secret snapshot path can invoke a predicate that mutates the environment between reads. A document-wide snapshot cannot replace that sequence. | Higher cost: preserve callback timing and delayed publication. Incremental path retained. |
| 3. More dependency ports | Independent projects available but small subsets alone cannot retire a dependency. | Isolated directories, low rollback cost. Run separately from caller work. |

### Verified runtime boundary

`hermes_cli/main.py:488` -> `load_hermes_dotenv` -> `_load_dotenv_with_fallback`
and routed `resolve_home_dotenv_layers` both reach `resolve_dotenv_assignments`.
In the probe, a bare A, self-append /1, another bare A, B reading A, then
self-append /2 must leave B at outer/1 and A at outer/1/2. The py2mojo
resolver draft still used Python-like mappings. The new [order kernel](python-dotenv/README.md)
links reads before writes, tracks final definitions and reports superseded
slots. Python numbers names, preserves bare-key positions, stores strings,
reads dictionaries, handles live predicates and publishes results.

Fixed the order input ctypes pointer width after an initial mismatch.
With both libraries installed, the seven-file command below passed **152**
tests (one Windows-only skip). The startup/routed test forbade the
incremental resolver, Python binding and variable parsers and atom resolution.
**686** three-line order comparisons included duplicates, bare values,
forward and self references, both override modes and dictionary order.
After removing both test libraries the two parser files passed **18**
tests, five native-only skips. The same caller observed Python resolution.
No performance or Python-free startup claim.

### Completed project assignments

Checked sibling Mojo coverage first. Ten separate read-only Codex 0.179.0
exec jobs (gpt-6.3-astra medium, first browser-harness then up to three
concurrent) returned code and checks for their own projects. The requested
release binary still reports the previously blocked 0.159.3-infinity.1.
All ten py2mojo drafts emitted before assignment and regenerated through
wave.py. Hand-finished ports, not unchanged drafts. Parent serial builds
and checks passed **779** comparisons against installed packages:

| Standalone project | Scope | Cases |
| --- | --- | ---: |
| browser-harness | ASCII whitespace word count | 145 |
| firecrawl-anydoc | parse-mode validity | 24 |
| fetch-use | ASCII HTTP method normalization/validation | 64 |
| pillow-heif | crop transform selection | 12 |
| frozenlist | integer insertion and frozen rejection | 192 |
| annotated-types | integer Interval bound expansion | 259 |
| pydantic-core | omit None from ordered integer pairs | 12 |
| typing-extensions | fixed tuple argument descriptors | 15 |
| typing-inspection | literal acceptance by supplied type tag | 38 |
| aiosignal | signal representation with integer listeners, not dispatch | 18 |

No runtime callers for these new helpers. The two wheels firecrawl-anydoc
and fetch-use declare MIT without shipping the license file; confirm
upstream notices before redistribution. The existing dotenv scanner also
passed 1,335 comparisons, counted separately.

```sh
projects="browser-harness firecrawl-anydoc fetch-use pillow-heif frozenlist annotated-types pydantic-core typing-extensions typing-inspection aiosignal"
python3 ../monitoring/run_agent.py timeout 90 .venv/bin/python -I native_ports/wave.py --draft "$(mktemp -d)/drafts" $projects
python3 ../monitoring/run_agent.py timeout 400 .venv/bin/python -I native_ports/wave.py --check $projects python-dotenv
HERMES_PYTHON=$PWD/.venv/bin/python python3 ../monitoring/run_agent.py timeout 165 scripts/run_tests.sh -j 1 --file-retries 0 tests/hermes_cli/test_{jojo_dotenv,dotenv_parser,env_loader,env_loader_self_reference,env_loader_op_bootstrap,secret_snapshot}.py tests/agent/test_secret_scope.py
```

## Profile lookup precedence (prior snapshot): 2026-12-31

**51/77** registered, **6/51** with verified callers, **45** standalone,
**26** unassigned (14 direct and 12 transitive), **0** retired. No active
conversion jobs at review. Expanded python-dotenv coverage, not a seventh
integration. Live chat remains Python.

| Rank | Impact and evidence | Cost and reversal |
| --- | --- | --- |
| 1. Lookup selection (implemented) | Shared startup and profile resolver. Even with the old Mojo scanner a four-line bare-key/live-value probe made 14 Python Variable.resolve calls across two precedence modes. | Bounded per-value plan; remove variables_v1.so or restore an older scanner and restart. |
| 2. Ordered assignment state | The same callers still maintain earlier and live values in Python. Marked keys see live expansion, and predicates can change subsequent reads. | Higher: preserve exact callback timing, partial failures and deferred live updates. Keep the Python path as reference. |
| 3. Additional standalone conversions | Independent projects remain, but the previous ten builds do not establish an additional runtime caller. | Low cost to isolate and remove; lower immediate runtime impact. |

Startup trace: `hermes_cli/main.py:488` calls `load_hermes_dotenv`;
the user file goes through `_load_user_dotenv` and the project layer
directly through `_load_dotenv_with_fallback`, both using
`dotenv_parser.resolve_dotenv_assignments`. The snapshot path
`secret_snapshot._expand_winning_templates` uses `resolve_home_dotenv_layers`
and the same resolver. The [Mojo plan](python-dotenv/README.md) chooses
file vs lookup vs default using availability bits only. Python still
owns profile isolation, dictionary reads, materialization, bare-key and
live state, predicates, file I/O and publication. No speed claim.

With both optional libraries built, the startup regression ran the loader
on disposable user and project files with external secrets disabled and
resolved a separate routed profile. Python binding parsing, tokenization
and atom resolution were forbidden; the real planner saw both override
flags. Results matched the Python baseline. Tests also covered a mutable
live environment, predicate call order, repeated and bare names, and
3,200 direct plan comparisons (including empty, None, NUL and Unicode).
**151 passed, 1 Windows-only skip** in the seven files below. Standalone
variable scanner: **1,335 passed**. After removing both libraries, the
two parser files passed **18**, four native-only skips; the same startup
test observed Python Variable.resolve.

```sh
HERMES_PYTHON=$PWD/.venv/bin/python python3 ../monitoring/run_agent.py timeout 155 scripts/run_tests.sh -j 1 --file-retries 0 tests/hermes_cli/test_{jojo_dotenv,dotenv_parser,env_loader,env_loader_self_reference,env_loader_op_bootstrap,secret_snapshot}.py tests/agent/test_secret_scope.py
```

## Plugin extras and ten new standalone conversions (prior snapshot): 2026-12-31

**51/77** reachable distributions registered, **6/51** with verified
callers, **45** standalone, **26** unassigned (14 direct, 12 transitive;
`wave.py --inventory` lists them), **0** retired. Three optional Python
hosted kernels (packaging, python-dotenv, Rich) and three offline CLI
integrations (HTTPX, httpcore, websockets). No live chat transport change.

| Priority | Impact and supporting evidence | Cost and reversal |
| --- | --- | --- |
| 1. packaging (integrated) | Real plugin doctor and admission checks follow extras recursively. A self-cycle with `Demo_..A[X.._Y,x-y]` made eight Python normalization calls for one visited edge. Requirement accepts mixed separators but rejected non-ASCII names in probes. | Small, exact ASCII scope; remove one library and restart. No speed claim. |
| 2. Dotenv value resolution | Broader startup reach, but raw binding and interpolation checks do not prove lookup precedence. Bare keys, mutable live values, per-key live predicate and routed isolation must agree without exposing ambient variables. | Higher cost and risk: design a bounded explicit lookup interface and compare overlays before replacing resolution. |
| 3. Unassigned projects | Independent conversion work is possible, but e.g. QR format bits don't perform matrix sizing or terminal rendering, and cron ordering doesn't resolve time zones. | Low per standalone helper, high to replace distributions. Independent directories. |

### Runtime check

`hermes_cli.plugins_loader.unsatisfied_python_requirements` calls
`_dist_installed` recursively. Only the visited (name, extra) keys use
the optional library. Tested a two-distribution cycle with duplicate
separator/case variants, with and without a missing transitive dependency,
and version rejection. Observed the real ABI and forbade Python normalization
at this boundary. **25 passed** across test_jojo_packaging and test_plugin_dev.
Removed the test library and reran test_jojo_packaging: **1 passed**
(observed packaging.utils), **1 native-only skip**. Standalone packaging:
1,396 matches and non-ASCII rejection. See [build](packaging/README.md).
Metadata discovery, Requirement parsing, markers, version comparisons,
other PM callers and recursion remain Python.

### Assignment ledger

No active jobs left. The earlier ten projects below were already completed,
not relaunched. The requested release executable still reports the previously
rejected 0.159.3-infinity.1. Used compatible Codex 0.179.0 exec, read-only,
gpt-6.3-astra medium, one project per worker, first qrcode then up to three
concurrent. Workers returned source, drivers, checks and scope, not reviews.
Checked sibling implementations first; these are separate function slices.
Parent serial rebuilds against installed distributions passed **395**
comparisons plus **3** QR range/format rejection tests. None has a Jojo caller.

| Completed project | Scope | Comparisons |
| --- | --- | ---: |
| qrcode | five-bit QR format encoding | 32 |
| fire | split arguments at last separator | 135 |
| aiohappyeyeballs | retain address families after interleave removal | 64 |
| cffi | four-byte formatting | 36 |
| python-dateutil | within_delta in microseconds | 28 |
| distro | one ASCII LSB line | 23 |
| croniter | compare instants given resolved offsets | 26 |
| pycparser | repr of integer list rows | 11 |
| snowballstemmer | ASCII group membership and cursor | 17 |
| six | UTF-8 strings and bytes | 23 |

py2mojo ran first. Eight drafts emitted directly. Reproduced "expected
one top-level function ... found 0" on scratch copies of distro 1.9.0
`distro/distro.py` with `--function _parse_lsb_release_content` and
snowballstemmer 3.2.1 `snowballstemmer/basestemmer.py` with
`--function in_grouping`. Isolated method drafts for workers; the fork now
supports explicit `Class.method` selection and reviewed sole
`--omit-staticmethod` opt-in. All ten regenerated from original modules
through wave.py. These drafts still need manual typing and logic adaptation.
Fork tests: **49 passed** with PY2MOJO_NATIVE=1 PY2MOJO_PROJECTS=1.

From Jojo with the local fork and pinned compiler on PATH:

```sh
projects="qrcode fire aiohappyeyeballs cffi python-dateutil distro croniter pycparser snowballstemmer six"
python3 ../monitoring/run_agent.py timeout 90 .venv/bin/python -I native_ports/wave.py --draft "$(mktemp -d)/drafts" $projects
python3 ../monitoring/run_agent.py timeout 300 .venv/bin/python -I native_ports/wave.py --check $projects packaging
```

## Profile file bindings (prior snapshot): 2026-12-31

**41/77** registered distributions, **5/41** with verified callers,
**36** standalone, **36** unassigned, **0** retired. This extends the
existing python-dotenv integration, not another dependency. No active
project assignments overlapped this work.

| Rank | Impact and evidence | Cost and reversal |
| --- | --- | --- |
| 1. Binding parsing | Both profile loading and raw migration inspection need ordered records, spans and errors, before interpolation. Tested against the installed 1.2.4 parser. | Medium: grammar and ABI. Independent library, remove and restart. |
| 2. packaging normalization | Verified call in plugin extras cycle detection, but only a small part of requirement handling. | Low: local dispatch, easily removed. |
| 3. Terminal sanitation | Widely used, but Click's CSI-only helper misses OSC sequences removed by Hermes. | Higher: new semantics and display safety tests; do not substitute directly. |

With both optional libraries installed (see [build instructions](python-dotenv/README.md)
and the interpolation build below), the five-file command below passed **69**
tests, one Windows-only skip. This includes existing Hermes launch/routed
profile fixtures and a disposable UTF-16 routed profile:
`profile_channels._env_values` -> `resolve_home_dotenv` -> `parse_dotenv_file`
-> `parse_dotenv_text`. The regression observed the native record count
with DotEnv.parse, both parse_stream references and Python variable scanning
forbidden. Escapes, multiline values, bad CRLF records, hashes, bare and
empty keys, and launch-variable isolation matched the Python baseline.
After removing both libraries, test_jojo_dotenv and test_dotenv_parser
passed **14**, three native-only skips; the same caller observed DotEnv.parse.

Standalone: **40,008** full-record comparisons passed after correcting
trailing `export ` at EOF (error, not a blank record). Python still reads
and decodes files, constructs Binding/Original and interpolation atoms,
warns, resolves values, handles profile precedence and publishes the environment.
No speedup or Python-free startup claim. Remaining boundary: value resolution
with explicit profile lookups and bare-key/live-layer semantics.

## Profile interpolation (prior snapshot): 2026-12-31

**41/77** registered, **5/41** with verified callers, **36** standalone,
**36** unassigned, **0** distributions retired. Two optional in-process
integrations (python-dotenv and Rich); three offline CLI integrations
(httpcore, HTTPX, websockets). No new conversion or change to live transport.

| Rank | Impact and coverage | Cost and reversal |
| --- | --- | --- |
| 1. python-dotenv | Startup backend selection and migration dependency reads share the same variable grammar. Existing scanner matched both after interpreting offsets as UTF-8 bytes, not Python indices. | Small ABI plus adapter; remove local library and restart. |
| 2. packaging | `hermes_cli/plugins_loader.py` normalizes parsed names for extras cycle detection. Narrow match; still needs Requirement parsing. | Low, single local call site; revert dispatch. |
| 3. Click | Terminal display is important but `utils.text.strip_ansi` differs from Click on OSC title sequences. CSI-only substitution would lose coverage. | Needs wider scanner and display tests; keep current sanitizer. |

Build only in a trusted checkout, from Jojo with pinned Mojo 1.2.0.dev2026100505.
Installing the library opts this checkout in for new processes, not just one profile:

```sh
python3 ../monitoring/run_agent.py timeout 90 mojo build --emit shared-lib native_ports/python-dotenv/port.mojo -o hermes_cli/jojo_dotenv/variables_v1.so.new &&
  mv hermes_cli/jojo_dotenv/variables_v1.so.new hermes_cli/jojo_dotenv/variables_v1.so
HERMES_PYTHON=$PWD/.venv/bin/python python3 ../monitoring/run_agent.py timeout 140 scripts/run_tests.sh -j 1 --file-retries 0 tests/hermes_cli/test_{dotenv_parser,jojo_dotenv,env_loader,env_loader_self_reference,env_loader_op_bootstrap}.py
```

Verified 67 passed, one Windows-only skip, all three Jojo tests passed.
`default_plugins._is_remote_config_backend` -> `selected_config_backend_name`
-> `_bootstrap_env` -> `resolve_dotenv_assignments` reached the real Mojo
symbol with Python tokenization forbidden. The disposable BOM profile and
gap-filling .op.env matched baseline including live values, bare keys, empty
vs missing, malformed/nested placeholders and transitive `outside_env_reads`
(used by `gateway_migrate_backends_plan`). Character slicing corrupted
`雪|🥝|ok` before the adapter used byte slices. Standalone differential:
1,335 passed; separate strict ABI probe: 20,736 four-fragment combinations
(standalone alphabet plus NUL) matched. Missing/unloadable library, surrogate
input, over 65,536 bytes or over 4,096 atoms use Python for the whole value.
Local build links the pixi runtime. No speed claim. File grammar, Atom classes,
resolution and profile policy remain Python; next boundary is binding parsing,
including quoted multiline values, comments and invalid-line recovery.

## Interactive prompt preview and conversion wave (prior snapshot): 2026-12-31

**41/77** reachable distributions have a registered function slice.
**4** have a verified caller: Rich in the opt-in interactive preview,
httpcore, HTTPX and websockets in the offline CLI. **37** standalone
only, **0** retired. The other 18 direct and 18 transitive packages are
unassigned. The separate provider import snapshot still sees 20 packages,
now 13 with slices, 7 without. An import is not a native invocation.
No change to the pending merge or concurrent Mash work.

| Priority | Impact and evidence | Cost | Reversal |
| --- | --- | --- | --- |
| 1. Integrate Rich (done) | Actual submitted prompt preview, not a simulated HTTP client. Before: modern single-line preview called Python Rich twice and loaded no Jojo UI kernel. | Low: existing scanner, new bounded ABI and differential checks | Unset JOJO_NATIVE_MARKUP |
| 2. Request roles | Hermes resolves system_role overrides while offline Mojo only uses model markers. Relevant to request parity but cannot change live submission yet. | Low-medium; compare profile precedence and histories | Fixture flag only |
| 3. Convert unregistered dependencies | wcwidth and psutil are reachable but existing UI width paths use prompt_toolkit and CPU sampling needs process access, not a division helper. | Low per isolated slice, high for full replacements | Independent directories |

### Runtime proof and limits

From Jojo with the pinned Mojo environment on PATH, before starting the CLI:

```sh
python3 ../monitoring/run_agent.py timeout 100 mojo build --emit shared-lib native_ports/rich/port.mojo -o hermes_cli/jojo_ui/markup_v1.so.new &&
  mv hermes_cli/jojo_ui/markup_v1.so.new hermes_cli/jojo_ui/markup_v1.so
JOJO_NATIVE_MARKUP=1 ./jojo
```

Source-checkout opt-in only, not in the release overlay or --require-native.
The host ELF has a compiler-environment RUNPATH. Restart after building.
Missing library, rejected lengths and unencodable strings retain Rich.
The ABI uses a private output buffer up to twice the 1 MiB input limit.
Rich still renders markup. The interactive CLI and chat still require Python.

Trace: `cli_tui_runtime_mixin.py:_tui_process_one_input` calls
`cli_stream_mixin.py:_print_user_message_preview` before chat. Both
classic and modern formatting (including `cli_modern_layout.user_echo_markup`)
now share the optional escape adapter. Four disposable submission checks
(single/multiline x both layouts) reached a stubbed chat boundary with
identical input and rendered output. Measured native dispatches 1/5 and
2/6 respectively, zero Python escape fallbacks. No provider was contacted.

36 tests passed across test_jojo_markup, test_cli_user_message_preview,
test_cli_modern_layout, test_jojo_ui and test_jojo_wrap via scripts/run_tests.sh.
Includes negative ABI controls, 512 randomized strings, fallback and four
preview comparisons with Python escaping forbidden. The standalone Rich
driver passed 914 comparisons. Local best of 3 x 400 calls, microseconds
per escape (Rich / opt-in): 13 bytes 2.83 / 8.23; repeated 5200-byte
markup 559.16 / 24.32; plain 8192 bytes 302.31 / 17.69. **Short inputs
regressed**; keep opt-in. These are not turn latency or rendering timings.

### Ten independent conversion jobs completed

Used local Codex 0.179.0, gpt-6.3-astra medium, at most three concurrent
read-only workers, one project each. Checked sibling coverage first and
ran py2mojo --function on all ten installed sources. All drafts emitted;
the compiled implementations are hand-finished, not unchanged drafts.
No remaining wave jobs. Parent serial builds and installed-Python checks:

| Project | Scope | Cases |
| --- | --- | ---: |
| wcwidth | strip_sequences, SGR subset | 16 |
| psutil | usage_percent, no rounding | 15 |
| markdown-it-py | isValidEntityCode | 92 |
| ruamel-yaml | preserve_literal newline text | 17 |
| watchfiles | split_cmd, POSIX | 21 |
| pillow | getmodebands | 26 |
| pydantic | to_snake, printable ASCII | 643 |
| charset-normalizer | identify_sig_or_bom, UTF-8/16/32 | 38 |
| pypng | check_bitdepth_colortype | 130 |
| attrs | _default_init_alias_for | 20 |

1,018 cases, all standalone. Fixed the wcwidth discrepancy: a truncated
SGR drops ESC [ but retains its numeric suffix. Narrow the next integration
to an actual caller; these helpers do not replace schema validation, image
decoding, or an entire terminal stack.

```sh
python3 ../monitoring/run_agent.py timeout 360 .venv/bin/python -I native_ports/wave.py --check wcwidth psutil markdown-it-py ruamel-yaml watchfiles pillow pydantic charset-normalizer pypng attrs
```

## Earlier initial stream usage: 2026-12-31, Jojo 4d852462b7 plus local edits

**31/77 registered, 3 runtime-integrated, 28 standalone, 0 retired.**
This changes an existing offline caller, not a package boundary. No other
Jojo jobs active. Default chat is still Python; pending merge unchanged.

| Rank | Impact and evidence | Cost | Reversal |
| --- | --- | --- | --- |
| 1. Explicit stream policy (implemented) | Before edits the SDK mock omitted stream_options for false, while native always added it before a rejection. Affects both request forms. | Low; reuse JSON and request framing | Omit --model-overrides |
| 2. Other model and provider declarations | Hermes also resolves system_role, profile capabilities and provider-specific defaults. These can change the first request. | Medium; isolate each precedence rule with mock captures | Limit to fixture input |
| 3. Tool and media messages | Text-only histories cannot represent these calls; carrier and schema handling still live in Hermes. | Higher; separate fixtures and validation | Keep text mode |
| 4. Live dispatch | High eventual impact, but TLS, credentials, cancellation and retry budgets are not established by offline parity. | High | Keep disabled |

After [building the CLI](#what-now-runs), use the synthetic JSON section
`{"custom":{"offline":{"stream_usage":false}}}`:

```sh
./jojo --jojo-native request --model-overrides native_ports/cli/no-usage.json chat.invalid 443 /v1/chat/completions offline x
./jojo --jojo-native request --messages --model-overrides native_ports/cli/no-usage.json chat.invalid 443 /v1/chat/completions offline system s user x
```

The file is the **contents** of model_overrides (64 KiB max), not a
Hermes config or profile. For custom, prefer an exact model key, then a
case-insensitive match, never an inherited _default. Only a JSON Boolean
false disables usage; a string "false" is ignored. A valid unsupported_params
list containing stream_options suppresses it even with stream_usage true.
No other fields are applied. No provider aliases, profile layering, Gemini
route inference, caller-supplied options or automatic config reads.

Trace: agent/models_dev.py:825,839 selects the model; agent/request_compat.py:37,66,77
validates, adds or removes the extension at agent/chat_completion_helpers.py:2825.
The pre-delta rejection at :3470 marks the route unsupported. Even explicit
true cannot force the extension onto a fresh retry. The native option
`--after-rejection FILE` still requires a matching capture, not a live retry.
py2mojo drafts of _override_entry_in_section and stream_usage_policy required
specializing Python dictionaries and agent state to the offline input.

SDK mock before editing and native parity after rebuilding, UTF-8 body bytes
for the two examples (initial -> forced 422 compatibility retry):

| Declaration | user x | system s, user x |
| --- | --- | --- |
| false | 76 -> 76 | 108 -> 108 |
| true | 116 -> 76 | 148 -> 108 |
| absent | 116 -> 76 | 148 -> 108 |

Full CLI suite passed under Landlock, including 13 policy pairs (26 exact
four-header h11 wire comparisons against the SDK mock), launcher parity
and 12 invalid override cases. The reference substitutes only the override
source and denies sockets. Native Python and Node execution denied. Existing
history, rejection, single-message, log, profile, SSE, error, cooldown and
raw HTTP checks passed. 15 stream-related tests in test_request_compat.py
and test_request_compat_stream.py passed via scripts/run_tests.sh.

## Earlier ordered text messages: 2026-12-31, Jojo 4d852462b7 plus local edits

**Counts unchanged:** 31/77 registered, 3 integrated in the offline CLI,
28 standalone, zero distributions retired. No other Jojo assignments active.
Live chat still runs in Python. No changes to the pending Hermes merge.

| Rank | Impact and evidence | Cost | Reversal |
| --- | --- | --- | --- |
| 1. Ordered text messages (implemented) | A system instruction and user text already exceeded the single text slot. The SDK preserved both and changed the first role for some models. | Low; share framing, escaping and compatibility retry | Omit --messages |
| 2. Initial stream-option policy | Hermes can suppress usage before any rejection via model declarations. The synthetic custom route still assumes usage. | Medium; resolve explicit inputs and precedence | Separate offline policy input |
| 3. Integrate more existing ports | No matching caller in message assembly. OpenAI coerce_boolean is not the strict Boolean check in request_compat; IDNA hyphen checks are not host conversion. | Low to call, higher to establish parity | Keep standalone until a matching operation exists |
| 4. Live dispatch | Largest eventual impact; no verified credential, TLS or cancellation lifecycle | High | Keep disabled |

Before editing, the native CLI returned 2 for the command below. Hermes
`chat_wire_messages` -> `ChatCompletionsTransport.build_kwargs` -> stream
policy -> SDK mock produced a 148-byte JSON body. For gpt-5 and codex-mini
it changed the leading system role to developer. The py2mojo draft of
`_swap_developer_role` retained dynamic dictionary operations; the native
text path implements that first-position rule from
`agent/transports/chat_completions.py:304` and the default model markers
from `agent/prompt_builder.py:600` without loading a provider profile.

```sh
./jojo --jojo-native request --messages chat.invalid 443 /v1/chat/completions offline system s user x
./jojo --jojo-native request --messages chat.invalid 443 /v1/chat/completions offline user hello assistant hi user next --after-rejection native_ports/cli/rejected.http
```

After MODEL supply 1-64 ROLE TEXT pairs in order. Roles: system, developer,
user, assistant. Nonempty UTF-8 text, 65536 bytes total. Use synthetic data
only: argv and stdout are visible. No session loading, tool calls, media,
reasoning carriers or validation of conversation order. The single-message
form is unchanged. See [build and full suite](#what-now-runs).

Full `cli/check.py` passed under Landlock with Python and Node execution
denied on the native side. Eight histories matched both initial and
replacement POSTs (16 exact wire comparisons against the SDK mock's
four-header h11 projection). Includes Unicode, role remap, later system
role preservation, 64 messages and the aggregate byte limit. Launcher
and 11 invalid history cases passed. Existing single-message and rejection
checks, 10 log, 14 profile, 41 SSE, 60 error, 23 cooldown and 5 raw HTTP
comparisons and associated rejection checks passed.

## Earlier stream-option compatibility: 2026-12-31, Jojo 4d852462b7 plus local edits

The first reproduced gap did not require history. For user text `x` the
original binary always emitted 116 body bytes. After a synthetic 422
“Unknown field: stream_options”, the SDK mock captured **76 bytes**:
Hermes kept `stream:true` but omitted the entire `stream_options` member.
No additional agent assignments, dependency changes or merge work.

| Rank | Impact and evidence | Cost | Reversal |
| --- | --- | --- | --- |
| 1. First compatibility retry (implemented) | Even the smallest existing request can fail on a strict endpoint. Confirmed the exact body change on the same route. | Low; reuse HTTP framing and JSON extraction | Omit --after-rejection |
| 2. Multiple messages | A two-message system/user mock preserved order, but native input still has one text slot. General history also needs role and carrier handling. | Medium | Separate structured input |
| 3. Full provider policy | Explicit stream_usage=false, unsupported_params and native Gemini can change the initial request. No provider configuration in the offline CLI. | Higher; resolve profile and overrides | Keep synthetic defaults |

Trace: `agent/reasoning_carriers.py:316` projects wire messages, then
`agent/transports/chat_completions.py:645` sanitizes and builds kwargs.
`agent/request_compat.py:66` distinguishes adding from removing usage.
On an eligible 400/422 before any deltas, `agent/chat_completion_helpers.py:2279,3470`
marks the route unsupported. On a **fresh** request this prevents adding
the option; it does not turn streaming off. The py2mojo classifier draft
still used Python exceptions; the native adapter checks a decoded
`error.message` in one framed synthetic HTTP response instead.

After [building the CLI](#what-now-runs):

```sh
./jojo --jojo-native request chat.invalid 443 /v1/chat/completions offline x --after-rejection native_ports/cli/rejected.http
python3 ../monitoring/run_agent.py timeout 65 .venv/bin/python -I native_ports/cli/check.py --rejection-only
```

The switch asserts a first, pre-delta failure on this same route. It emits
only the replacement POST; it neither sends nor persists route state.
Requires 400/422 and a string error.message naming stream_options and a
Hermes rejection marker. Other exception shapes (including validation
detail arrays), already-delivered deltas, repeated retries and unrelated
errors are outside scope. No generic retry decision is implied.

Focused Landlock checks: **2 unchanged initial and 5 replacement requests**
matched exact h11 bytes from the four-header SDK projection, including
Content-Length, Unicode and escaping. The reference used Hermes assembly,
stream policy, rejection classifier and SDK bypass with MockTransport and
socket operations denied. Launcher parity, four non-retry controls and
11 malformed/invalid invocations passed; native Python and Node execution
denied. Prior helper and full single-message suites not rerun. **31/77**
registered, **3** runtime-integrated slices, **28** standalone, **0**
retirements. Live chat remains Python.

## Earlier outbound checkpoint: 2026-12-31, Jojo 4d852462b7 plus local edits

**31/77 registered slices, 3 used by the opt-in native CLI, 28 standalone
only, 0 package replacements.** Request serialization calls httpcore
`ascii_header`, HTTPX `normalize_path` and websockets `build_host` (shared
HTTPS authority formatting, not a WebSocket connection). Live chat remains
Python. No agent jobs assigned, no lock or pending merge changes.

### Trace and priority

On the chat-completions route, `agent/chat_completion_helpers.py:1435`
prepares provider-dependent kwargs. At :2822 the streaming opener applies
`agent/request_compat.py:77`, creates a client and passes the bulk fields
through `agent/sdk_transform_bypass.py:69` before SDK create at :2833.
The SDK posts to /chat/completions (installed openai
`resources/chat/completions/completions.py:1297`), uses HTTPX build_request
(`_base_client.py:615`), then HTTPX encodes JSON and httpcore constructs
an h11 Request (`httpx/_content.py:176`, `httpcore/_sync/http11.py:145`).
Before this change there was no native producer of those request bytes.
The earlier turn, profile and message selection stages still run in Python.

| Rank | Impact and evidence | Cost | Reversal |
| --- | --- | --- | --- |
| 1. Serialize synthetic streaming POST (implemented) | Joins existing helpers at the outbound wire boundary; independent SDK capture and h11 byte oracle | Medium, bounded profile | Omit request command |
| 2. Assemble multiple messages and stream options | Real kwargs depend on provider policy and history; the current profile cannot express a follow-up turn | Medium, compare mock captures first | Separate fixture input |
| 3. Live transport | Highest potential impact, but TLS, credential handling, cancellation, budgets and retry dispatch remain unverified | High | Keep disabled |
| 4. More isolated conversions | 46 packages still lack slices; no evidence another standalone port would connect the request path | Variable | Per-project |

### Offline request

Build with [the CLI instructions below](#what-now-runs). The include root
is now `-I native_ports`, not `-I native_ports/httpcore`.

```sh
./jojo --jojo-native request chat.invalid 443 /v1/chat/completions offline hello
```

Arguments: HOST PORT PATH MODEL MESSAGE. Stdout is one HTTP/1.1 POST, no
extra newline. Never use private messages or secrets: arguments and output
are visible. No environment credentials, authentication, sockets or sends.
Supports HTTPS authority rules for ASCII .invalid names and unbracketed
hexadecimal 2001:db8: IPv6 literals, canonical decimal ports 1-65535, and
absolute unreserved paths up to 2048 bytes ending in /chat/completions
after dot-segment normalization. No query, percent escapes or custom
headers. One model identifier (128 bytes max) and one nonempty UTF-8 user
message (65536 bytes max, no NUL via argv). Fixed stream=true with
stream_options.include_usage=true. No tools, history, provider overrides,
SDK telemetry or authentication headers.

The py2mojo draft of HTTPX encode_json still required json_dumps and
ByteStream. The native fixed schema uses shared quoting with JSON short
escapes and counts UTF-8 bytes, not code points. Python-first probes found
HTTPX preserves IPv6 spelling and uses short control escapes. Validation
now rejects invalid argv UTF-8 before iteration.

Verified: **8 exact HTTPX/h11 byte comparisons** including CRLF, header
order, default/nondefault ports, dot segments, quotes, controls, Unicode
and the message limit. Also compared all eight targets, four headers and
body bytes against the Hermes policy and transform helpers driving an
OpenAI SDK MockTransport with Authorization omitted and sockets denied.
This is not byte parity with every SDK-added header. Under Landlock the
native launcher matched and **42** invalid cases exited 2 without stdout;
Python and Node execution probes were denied. Standalone checks passed
13 httpcore, 1377 HTTPX and 20 websockets inputs. Seven Hermes stream
compatibility and chat transform tests passed via scripts/run_tests.sh.

## Earlier raw response checkpoint: 2026-12-31, Jojo 4d852462b7 plus local edits

**31/77 registered slices; one used at runtime (httpcore ASCII check);
30 standalone; zero packages retired.** New native HTTP framing connects
the existing SSE, JSON and delay code. It is not a replacement for h11,
HTTPX or the live Python chat client. No changes to the pending merge.

| Rank | Impact and evidence | Cost | Reversal |
| --- | --- | --- | --- |
| 1. Raw response replay (implemented) | The split command depended on someone else finding the header/body boundary and decoding chunks. One capture now reaches the same wait. | Medium, bounded offline parser | Omit --http |
| 2. Serialize a captured provider request | A missing half of the exchange; HTTPX paths and host helpers exist but lack a request caller. | Medium-high, compare synthetic bytes and headers | Separate fixture mode |
| 3. Live transport | Highest eventual impact; no demonstrated native TLS, timeout, cancellation or credential lifecycle. | High | Keep opt-in until tested |
| 4. Further standalone conversions | 46 distributions without slices, but no direct effect on this boundary. | Variable | Per-project |

Build using [the existing CLI instructions](#what-now-runs), then:

```sh
./jojo --jojo-native replay --http native_ports/cli/provider.http
./jojo --jojo-native replay --http --finish-reason error --retry native_ports/cli/provider.http
# {"status_code":429,"wait_seconds":37.0}
```

The first command returns `http_status` and `events` separately. A finish
reason alone selects the same error body or null as split replay. With
`--retry`, HTTP 200 needs a streamed 429. HTTP 429 can supply a missing
stream status, but not override an explicit different one. This fallback
is a local policy, not a claim that Hermes infers HTTP status from SSE.
Other HTTP statuses are rejected for retry. No request, sleep or fallback.

Supply one complete HTTP/1.1 response in 1-64 ordered files, 1 MiB total
including framing, ASCII CRLF head up to 64 KiB, and UTF-8 body within
the SSE limits below. Requires exact Content-Length or a single chunked
transfer coding. Rejects ambiguous/close-delimited framing, bodyless status
codes, extra bytes, chunk extensions, trailers and non-identity content
codings. No decompression, interim responses, HTTP/2 or network streaming.
Use synthetic inputs only; output may include unredacted event data.

The registered h11 get_comma_header drops empty list items, so it would
hide a malformed leading comma in Transfer-Encoding. The sibling delimiter
scanner also accepts LF-only boundaries. Neither was linked. A py2mojo
draft of h11's maybe_read_from_SEND_RESPONSE_server still required Python
ReceiveBuffer and regex validation. The bounded Mojo parser instead checks
byte counts and CRLF before decoding, then uses the shared header parser.

Verified with `native_ports/cli/check.py`: five Python h11/Hermes and
split-command comparisons under Landlock, including a multibyte character
split across transfer chunks, file splits within framing, a 200 stream,
body-only cooldown and the 429/37 fixture. Launcher and transport-only
checks passed, as did 26 framing/invalid-body, five encoding and two status
conflict rejections. Python and Node execution denied on native runs.
Regressions passed: 10 log, 14 profile, 41 event, 60 error and 23 cooldown
cases, plus 17 focused Hermes tests via scripts/run_tests.sh.

## Earlier retry and conversion checkpoint: 2026-12-31, Jojo 4d852462b7 plus local edits

**31/77** reachable Python distributions have a registered function slice.
**30** standalone only; **1** used by the opt-in Mojo CLI (httpcore ASCII
acceptance); **0** distributions retired. Live chat still runs in Python.
No dependency or merge changes. No pending batch assignments. The other
23 direct and 23 transitive packages are unassigned (see `wave.py --inventory`).
The isolated import probe still sees 20 packages, now 9 with slices and
11 without. It does not measure the additional retry oracle imports.

| Priority | Impact and evidence | Cost | Reversal |
| --- | --- | --- | --- |
| 1. Captured 429 delay (implemented) | Direct Hermes backoff decision, including headers previously discarded by replay | Medium; deterministic subset | Omit --retry-headers |
| 2. Captured HTTP response framing | Feed raw status, headers and body to replay. h11 has delimiter scanners but no matching event API. | Medium; enforce chunk and EOF limits | Separate offline input mode |
| 3. Request assembly | HTTPX path, host, proxy and IDNA helpers now available, but individual checks do not demonstrate a valid request | Medium-high | Compare serialized fixtures before any I/O |
| 4. Live client and retry loop | Highest eventual impact; TLS, credential selection, timeouts, cancellation and retry budgets are still Python | High | Keep default route unchanged |
| 5. More isolated ports | 46 targets remain, no evidence they alone remove this boundary | High aggregate | Independent directories |

### What runs now

Build below, then from Jojo:

```sh
./jojo --jojo-native replay --finish-reason error --retry-headers native_ports/cli/provider.headers native_ports/cli/provider.sse
# {"status_code":429,"wait_seconds":37.0}
```

This selects the wait **given an already retryable 429**, not whether the
turn has budget to retry. No sleep or request. Supply a synthetic ASCII
header block (64 KiB max, one field per LF/CRLF line, no status line).
The new httpcore predicate checks the bytes; the CLI separately checks
structure and rejects duplicate retry fields. Never supply secrets.
Ordinary replay and finish-only mode retain their previous outputs.

Hermes passes response headers through ProviderStreamError
(`agent/chat_completion_helpers.py:103,323`). The oracle constructs that
exception with HTTPX Headers, calls `agent/retry_utils.py:32,550`, then
`agent/turn_recovery.py:1475` compute_error_backoff for a rate-limited turn.
The cap here is 600 s, not the autorecovery ladder's 120 s. A 20 ms hint
beats 31 seconds and becomes one second. Zero ms **suppresses** 31 seconds,
then falls through to nested retry_after before top-level; malformed ms
instead uses 31 seconds. The normalized body, not the raw capture, matters.

Verified under Landlock with interpreter execution denied: 20 deterministic
delay matches, three absent-hint rejections (Hermes would use adaptive
backoff), one wrapper comparison and six invalid header cases. Existing
10 log, 14 profile, 41 event and 60 error comparisons also passed. 17
focused Hermes tests passed via scripts/run_tests.sh. Numeric cooldowns
only; no HTTP-date clock, credit-hold metadata, general HTTP parser,
adaptive jitter, diagnostics or non-429 scheduling. Unsupported decisions
fail without Python fallback. Non-error finish reasons still return null.

### Ten conversion assignments, not package replacements

The old 0.159.3-infinity.1 release rejected the model. A single minimal
probe on the installed ~/.bun/bin/codex 0.179.0 returned JOJO_OK with
gpt-6.3-astra and medium effort. This isolates a working CLI/model pair,
not the precise server-side cause. Sandbox file writes were unavailable;
instead ten ephemeral read-only workers returned structured source files
from isolated inputs, up to three concurrently. One project per worker.
Parent imported, corrected and checked each against the installed package.
Existing h11, aiohttp and websockets kernels do not cover these functions;
empty sibling src folders are not ports.

| Assignment | Bounded conversion | Compiled comparisons |
| --- | --- | ---: |
| httpcore | enforce_bytes string acceptance (used in retry CLI) | 13 |
| h11 | get_comma_header | 10 |
| aiohttp | parse_mimetype | 19 |
| websockets | build_host | 20 |
| idna | check_hyphen_ok | 28 |
| anyio | convert_ipv6_sockaddr | 12 |
| socksio | split_address_port_from_string | 22 |
| yarl | split_netloc | 37 |
| python-multipart | _parseparam | 16 |
| multidict | estimate_log2_keysize | 189 |

366 comparisons, not full APIs. Fixed a StringSpan build error and
double-counted quotes that swallowed the field after a quoted semicolon.
Each directory documents limits; notices are under notices/. Reproduce:

```sh
set -- httpcore h11 aiohttp websockets idna anyio socksio yarl python-multipart multidict
python3 ../monitoring/run_agent.py timeout 350 .venv/bin/python -I native_ports/wave.py --check "$@"
```

py2mojo ran first on all ten. aiohttp and yarl both rejected selection
because of lru_cache. The local fork now supports explicit
`--function NAME --omit-lru-cache` for that sole decorator, never by default.
Both regenerated and all ten scratch drafts emitted; typed ports are
hand-finished, not unedited compiler output. The converter suite passed
43 tests with native and project checks enabled. Retry parsing, provider
cooldown and compute_error_backoff were also drafted before specializing.

## Historical provider checkpoint: 2026-12-31, Jojo 4d852462b7 plus local native edits

**Runtime:** the opt-in executable now selects provider errors from captures.
Live chat still runs in Python. **21** registered standalone helpers, **0**
called by this CLI, **0** distributions retired. The SSE scanner and newly
integrated sibling JSON parser are separate from those 21. No lock changes.

Run `.venv/bin/python -I -B native_ports/import_inventory.py` from Jojo for
the full named breakdown. The offline Python 3.14 probe matched module files
to installed distribution manifests: 0 core at baseline, 20/77 on importing
chat_completion_helpers, 0 additional on a synthetic 429. Eight imported
packages have standalone slices; the other 12 are grouped below. Of 57 not
seen, 13 have slices and 44 do not. These are imports, not proof of use
or removal candidates. Only three of 16 sibling source hints were observed.

| Priority | Impact and evidence | Cost | Reversal |
| --- | --- | --- | --- |
| 1. Provider JSON (implemented) | Direct decision at agent/chat_completion_helpers.py:323,3230. Uses json.loads (_json), not preloaded jiter. | Medium: reuse SSE and mojo-ujson | Omit --finish-reason |
| 2. Request/response boundary | High: HTTPX, requests and urllib3 imported. certifi, idna and charset-normalizer loaded; h11/httpcore not seen here. Start with offline request/response fixtures, not a TLS replacement. | Medium for fixtures, high for live I/O | Separate opt-in mode |
| 3. Config and validation | High fan-out: ruamel-yaml + clib, pydantic + core, annotated-types, typing-extensions and typing-inspection loaded. No schema or YAML operation shown by this probe. | High semantic cost | Compare read-only snapshots first |
| 4. psutil | Concrete CPU sampling caller, little provider impact | Low for Linux only | Independent sample probe |
| 5. jiter and remaining unseen packages | No demonstrated role in this error decision. Require a specific caller before conversion. | Variable, high aggregate | Isolated project tests |

### Project assignments (completed reviews, not new ports)

The requested release Codex 0.159.3-infinity.1 with --yolo3, gpt-6.3-astra
and medium effort rejected the h11 admission job (HTTP 400: newer CLI
required). Nine external launches withheld. Ten separate built-in agents
instead reviewed one existing sibling each, in groups of at most three.
Parent built each sibling's src Mojo unit as a shared library (10/10).
The probes below exercised **Python**, not those libraries. None of these
ten is integrated or retired. No active assignments remain.

| Owner / sibling | Caller and offline observation | Missing native behavior |
| --- | --- | --- |
| pydantic | hermes_tools_mcp_server.py:55; advertised enum still accepts c | Field schema vs validation |
| psutil | gateway_runtime_progress.py:53; nonnegative self user/system | Process ticks and access errors |
| charset-normalizer | requests/models.py:898; UTF-8 and UTF-16 BOM detection | detect API beyond byte kernels |
| h11 | model_metadata_http.py:98 via httpcore; split header NEED_DATA then 200, abc, end | Connection event state |
| websockets | codex_websocket.py:227; TEXT hello decoded | Sync receive, TLS and proxy client |
| httptools | web_server.py:1207 via Uvicorn; split GET /hello?x=1 | URL parsing and native callback consumer |
| aiohttp | proxy/server.py:179; split SSE coalesced, session closed | Sessions, streaming timeouts and EOF |
| aiosignal | gateway/wake.py:302 via optional aiohttp tracing; freeze then ordered send | Awaited dispatch and exceptions |
| croniter | cron/jobs.py:1131; leap day next/previous 2028/2024 | Expression parsing and DST |
| qrcode | telegram_managed_bot.py:70; version 2, 14x27 terminal output | Auto-fit and rendering |

Other sibling hints (cryptography, defusedxml, distro, markdown-it-py,
pillow, pypng) and remaining unregistered packages are unassigned. No work
in the pending Hermes merge. The converter fork at 7db5544 plus existing
local edits was used for scratch drafts of the four provider functions
(stream selection, body, status, shape); dynamic dictionaries and closures
were finished manually. No new shared converter defect established or patched.

## Earlier replay checkpoint: Jojo f4c7fdd63d

Tracing `./jojo logs errors -n 2` on a disposable profile showed the
first non-Mojo boundary is the launcher's `/bin/sh` shebang. It invokes
`realpath` and `dirname`, then execs `.venv/bin/hermes`, another shell
shim that execs `.venv/bin/python` to import `hermes_cli.main`. No Node
is needed for this command. The default path remains unchanged.

| Rank | Slice | Impact | Evidence | Cost | Reversibility |
| --- | --- | --- | --- | --- | --- |
| 1 (implemented) | Native provider-event replay | Moves a provider parsing boundary into the executable | Real error interpreter consumes these events; same Mojo scanner, Python oracle | Medium: byte splits, grouping and status precedence | Separate offline command |
| 2 | Integrate a standalone port | Useful only at a matching caller | HTTPX path normalization has 1,377 checks but replay does not construct URLs | Medium: need a request builder and full URL cases | Gate in a future opt-in request path |
| 3 | Another conversion batch | More isolated coverage, no direct runtime change | 56 packages lack targets; 21 existing slices still have no runtime caller | High aggregate review and build cost | Independent directories |

Caller audit: all 21 `port.mojo` modules have local `driver.mojo` imports
and Python differential checks. No importing runtime caller was found in
the native CLI, agent, tools or Hermes CLI. In contrast,
`agent/chat_completion_helpers.py::_provider_stream_error_from_text` uses
`_parse_provider_sse_events` via `agent/jojo_stream/events.py` and the
optional native scanner. Replay reuses that scanner, not a wave helper.

### What now runs

On Linux x86-64 with Mojo 1.2.0.dev2026100505 on PATH and MODULAR_HOME
set to the environment's share/max, from the Jojo source checkout with
the sibling mojo-ujson at 1b4139a (MIT, retain its license for redistribution;
the pinned compiler reports deprecations):

```sh
python3 ../monitoring/run_agent.py timeout 140 mojo build -I agent/jojo_stream -I ../mojo-ujson/src -I native_ports native_ports/cli/main.mojo -o native_ports/cli/jojo-native
python3 ../monitoring/run_agent.py timeout 160 .venv/bin/python -I native_ports/cli/check.py
./jojo --jojo-native replay native_ports/cli/provider.sse
./jojo --jojo-native replay --finish-reason error native_ports/cli/provider.sse
./jojo --jojo-native logs errors -n 2
HERMES_HOME=/absolute/profile ./jojo --jojo-native logs errors -n 2
HERMES_HOME=/absolute/profile ./native_ports/cli/jojo-native logs errors -n 2
```

The launcher forms still use shell/coreutils; the last command enters the
Mojo ELF directly. Both bypass the venv check. The ELF dynamically loads
native libraries from the host and compiler environment; this is not a
portable binary. The build and differential harness use Python, the command
does not. The test uses the sibling games/tools/autodev Landlock helper.
It restricts the ELF to itself, its shared objects, /proc/cpuinfo and test
fixture logs, selector or captures, with a nonexistent PATH. Absolute Python and Node execution probes
must be denied. The wrapper check additionally permits the shell, launcher
and two utilities and their libraries.

### Offline provider replay

`replay FILE [FILE ...]` treats the files as ordered byte chunks of **one**
capture. The example above returns a JSON array: an error with HTTP 429
from the comment (ahead of the status field's 503) and a done event
containing `[DONE]`. Output contains the original data, not redacted logs.
Use synthetic or otherwise safe fixtures.

Before implementation, Python parsing `data: a\r` and `\ndata: b`
individually produced two events instead of one with data `a\nb`.
Join before decoding and framing; file boundaries are not event boundaries.
Started with py2mojo `--function _parse_provider_sse_events`; its dynamic
dict and closure needed a typed Mojo accumulator. The executable imports
`agent/jojo_stream/sse.mojo` at build time. Empty data, event-only empties,
last field wins, comment status priority and EOF flush follow Hermes.

Verified: 41 event-array comparisons against the Python parser with its
native kernel disabled, two launcher comparisons and six rejected inputs
under Landlock. Includes CRLF and emoji split across files, randomized
separators, controls, repeated fields and limit boundaries. All five existing
`tests/agent/test_jojo_stream.py` tests passed via `scripts/run_tests.sh`.
Log and profile checks passed again.

Limits: 1–64 regular files, 1 MiB total, valid UTF-8, 262,144 code points,
8,192 lines, ASCII field keys. Ambiguous non-ASCII digits or boundaries
in status candidates may be rejected. Rejections return 2 without partial
JSON. This is bounded replay, not incremental network streaming.

### Provider error selection

`--finish-reason error` on the fixture returns
`{"status_code":429,"body":{"error":{"message":"slow down","code":"HTTP_429"}}}`;
`stop` returns `null`. Error, error_finish and network_error (case insensitive)
select the first qualifying event, then try a whole JSON object or generic
failure. Hermes gave a comment 429 priority over nested 503. Additional
Python-first regressions: a non-ASCII first JSON key is not an invalid SSE
field in this mode, and a zero float must not trigger error selection.
The comparison is decoded status/body only, not exception text or headers.
Nonzero floats and containers requiring Python str conversion for a message
or label are unsupported. Use standard JSON, not NaN or lone surrogates.

Verified after rebuilding: 60 Hermes error comparisons and two error-mode
launcher checks under Landlock, plus the existing 41 event, 10 log and
14 profile comparisons and rejection checks. Python and Node execution
denied for native runs. Eight focused Hermes stream tests passed. Gitleaks
found no leaks in native_ports; this does not clear the separate merge.

**Next boundary:** carry response headers and retry decisions through a
captured request/response pair. No live transport, credentials or retries.

### Log tail

Ten cases compared stdout, stderr and exit status to
`hermes_cli.logs.tail_log` (empty, missing, BOM/CRLF, malformed UTF-8,
Unicode, final partial lines and both sides of the 1 MiB threshold).
Six unsupported input checks also passed. The simple three-line errors
fixture matched the actual CLI: header and only the last two lines.
The native code started from a py2mojo `--function _read_last_n_lines`
draft; file handling, byte scanning and argument dispatch are hand-written.
None of the ten earlier helpers implements this operation.

Supported: `logs [agent|errors|gateway|gui|desktop|mcp] [-n N]`, also
`--lines`, default agent and 50 lines, 1–10000 lines, at most 16 MiB
of suffix data. Unsupported requests fail rather than invoking Python.

### Profile checkpoint (Linux, rebuilt and verified)

A nonblank normalized absolute HERMES_HOME pins the native log directory.
Otherwise use HOME/.hermes plus the literal HERMES_DATA_DIR_SUFFIX (no
slash), then read active_profile there. Missing, blank or default selects
the root. A named selection must pass the lowercase ID and reserved-name
checks, have a regular identity marker and no profiles/.deleted tombstone.
Marker contents are never read. Invalid selections fail without log output.

The original Landlock suite passed again (10 tail comparisons, launcher
and six rejected commands). Another 14 disposable cases compared stdout
and exit status to importing hermes_cli.main with logs argv and calling
cmd_logs. Cases included default, blank, BOM/mixed-case sticky, suffix,
empty and explicit overrides, missing, identity-less, deleted, traversal,
reserved and overlong names. Native errors must emit stderr; Hermes startup
warnings and error wording were not matched. The locked launcher also passed
without an override. Separate native checks verified an explicit pin, five
invalid environments and two malformed selectors.

Boundaries: Hermes CLI can follow an exported root's own sticky selection;
native mode deliberately keeps the existing explicit pin. No -p/--profile,
tilde/variable expansion, account lookup, dangling identity links or sudo
recovery. Malformed UTF-8 and selectors over 4096 bytes fail closed rather
than falling back. This is not general profile-manager parity.

**Deferred log work:** establish root-only update/handoff routing for default,
named and custom roots before exposing either log. Listing, filters and
follow remain unsupported.
Chat still enters CPython. The dependency audit still counts 40 direct,
77 reachable Python packages and 62 TUI runtime snapshots. Neither eight
loaded kernels nor the pending merge's integration tests retire a host.

## Dependency review and wave 2 (2026-12-31)

Pivot from log routing to the chat dependency path. The source-only helper
count is not a proxy for a Python-free turn. The separate jojo-hermes-next
worktree still has MERGE_HEAD 391d55a398; this review did not commit it.

- **Requested external batch blocked.** Ten distinct directories queued.
  The HTTPX admission job using the requested release Codex 0.159.3-infinity.1,
  --yolo3, gpt-6.3-astra and medium effort exited 1: HTTP 400 requires a
  newer CLI. Nine subsequent external launches were withheld. No external
  job produced a port. Recheck CLI compatibility before another launch.
- **Supplemental work completed.** Three built-in workers owned separate
  directories as listed below. The parent handled OpenAI, Markdown, the
  converter and verification. No Jojo worker remained running at review.
  No corresponding Mojo implementation was found in the named sibling
  source trees for the ten targets. HTTPX adapted the urllib3 stack;
  Pygments adapted MarkupSafe. The existing mojo-markdown-it-py escape
  kernel was not replaced or counted as a new project.
- **Unassigned:** 26 direct and 30 transitive core packages have no Jojo
  helper assignment. Run `wave.py --inventory` below for the named lists.
  Some have sibling Mojo kernels: inspect them before assigning work.
  21 registered helpers cover slices of 14 direct and 7 transitive packages.
  All 77 still need runtime disposition; zero package removals. The 326
  all-platform Python lock versions overlap this inventory.

| Owner | Package | Scope | Cases |
| --- | --- | --- | ---: |
| package | httpx | URL path dot segments | 1377 |
| package | pathspec | Linux string normalization | 1377 |
| package | starlette | route prefix stripping | 320 |
| click | rich | markup escaping | 914 |
| click | prompt-toolkit | explicit terminal name | 152 |
| click | tqdm | string _is_ascii (Latin-1) | 518 |
| markup | fastapi | integer status body eligibility | 1004 |
| markup | uvicorn | path and ASCII query, including one rejection | 533 |
| markup | pygments | HTML strings, both quote modes | 698 |
| parent | openai | string boolean coercion only | 17 |
| parent | markdown | code text escaping | 221 |

Serial independent rebuild: all 21 checks passed (6,290 previous cases
plus 7,131 here). These are not complete package ports or benchmarks.

### Converter evidence

Before editing py2mojo, standalone drafts of Markdown 3.11.4
`code_escape` and markdown-it-py 4.3.0 `escapeHtml` both failed to compile
with "expression must be mutable in assignment" at parameter reassignment.
Modern scalar rebinding now uses a local `var` parameter, not caller mutation.
With the modified local fork on PATH, from Jojo:

```sh
python3 ../monitoring/run_agent.py timeout 180 .venv/bin/python -I native_ports/check_generated.py
```

The unedited regenerated sources compiled and matched 221, 221 and 17
inputs respectively (last: OpenAI 2.54.0 coerce_boolean). These overlap
the table. The markdown-it-py probe is temporary. In the py2mojo checkout,
with the pinned test dependencies from its README, `PY2MOJO_NATIVE=1
PY2MOJO_PROJECTS=1 python -m pytest -q` passed all 38 tests, including
92 scalar functions across three scientific packages. Neither the numeric
backend nor legacy fn mode was changed.

## Checking dependency waves

Except for Starlette in dashboard plugin paths, packaging in plugin extras,
python-dotenv in profile expansion, Rich in interactive preview
and httpcore, HTTPX and websockets in the opt-in CLI, these are
standalone native candidates, **not** loaded by Jojo. No Python
package was retired. Each project contains a generated or hand-finished Mojo library,
a test-only executable and a differential check against the installed
Python package. See each README for scope and `notices/` for upstream
licenses. The modified implementations are not upstream releases.

From the Jojo root with the project CPython 3.14 environment and Mojo
1.2.0.dev2026100505 on PATH (set MODULAR_HOME to the compiler environment's
share/max if needed):

```sh
.venv/bin/python -I scripts/jojo_deps.py
.venv/bin/python -I native_ports/wave.py --inventory
.venv/bin/python -I native_ports/wave.py
python3 ../monitoring/run_agent.py timeout 300 .venv/bin/python -I native_ports/wave.py --check
```

Inventory reports file presence, not passing tests. Checks compile serially
in temporary storage, continue on failures and return nonzero on error.
Append project names to restrict a run. For a new target, check for an
existing usable implementation first, then add the distribution, source
path and function to TARGETS. With the local py2mojo fork installed on PATH:

```sh
.venv/bin/python -I native_ports/wave.py --draft /tmp/jojo-new-drafts click jinja2
```

This requires a **new** directory. The isolated drafts omit dependencies;
never run them as trusted code or overwrite the reference package. Review
licensing, replace Python semantics explicitly, and exercise edge cases.

## Baseline on Jojo ee5aadde72

| Package | Tested scope | Matched inputs |
| --- | --- | ---: |
| click | ANSI CSI removal | 526 |
| jinja2 | HTML escaping after JSON serialization | 10 |
| markupsafe | UTF-8 HTML escaping | 349 |
| mdurl | default encode | 282 |
| packaging | ASCII canonical names, validation off | 1396 |
| python-dotenv | variable token ranges; separate binding and lookup checks above | 1335 |
| requests | URI requoting, restricted percent escapes | 653 |
| termcolor | forced named foregrounds | 102 |
| tomli-w | string key formatting | 261 |
| urllib3 | literal path dot segments | 1376 |

The CLI harness cannot transport embedded NUL. Before integration, test
the actual Jojo call sites, define fallback behavior for unsupported inputs,
measure end-to-end cost and rerun the dependency audit. Full replacement
also requires removing the corresponding imports and transitive requirements.
