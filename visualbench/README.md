# Jojo walkthrough · read a file and verify the result

[Install Jojo](../JOJO.md) first. Both `./jojo` and `.venv/bin/hermes` use the
same environment in this checkout. Native modules are optional; the preview
is not a new model or a standalone replacement for Python.

![Desktop report of the offline file-reading task and CLI comparisons](desktop.png)

[Mobile report](mobile.png) · [Machine-readable results](results.json)

## 1. Check the active build

```sh
./jojo --jojo-status --require-native
./jojo --help
./jojo chat --help
```

Expect eight Mojo checks: turn graph and overlap, provider SSE, Unicode SSE,
compaction budgets, terminal cells, catalog, catalog scoring and English
stemming. See the [migration audit](../JOJO.md#migration-audit) for the
remaining runtime dependencies. The captures above
predate the terminal scanner. Status checks library availability,
not dispatch on every task. The help banner still says **hermes**.

### Startup measurements

Run `.venv/bin/python visualbench/boot.py --runs 3` for fresh subprocesses
with an isolated home. The dispatch probes replace the chat handler, not
the parser or startup hooks. They do **not** measure first frame or model
latency. Git history, filesystem caches and host load affect the results.

Local medians in seconds before (cc211c2786) and after the startup changes,
three fresh processes each on the same checkout with a warmed test home:

| Probe | Before | After |
| --- | ---: | ---: |
| TUI dispatch | 1.769 | 0.633 |
| Classic dispatch | 0.690 | 0.621 |
| Help | 1.877 | 1.265 |
| Chat help | 0.725 | 0.700 |
| TUI help | 1.842 | 1.314 |
| Version | 5.138 | 3.505 |

All four help/version stdout comparisons matched byte for byte before
committing (the version string includes Git provenance).

### Stream and continuation costs (v0.5 preview)

Local host builds compared to v0.4.0, median of seven batches. Inputs were
constructed outside the timed loop. These are isolated calls, not model
throughput or UI latency. Run `.venv/bin/python -I visualbench/stream.py`
with each matching checkout and overlay to compare on your machine.

| Operation | Before | After |
| --- | ---: | ---: |
| Probe ordinary delta (leading space, Hello) | 1.77 us | 0.39 us |
| Read one short Unicode data event | 3.72 us | 1.09 us |
| Read one 16 KiB ASCII payload | 5.91 us | 6.17 us |
| Exact 24,576-character overlap | 7.04 us | 1.48 us |
| Periodic 24,576-character ASCII overlap | 364.39 us | 259.74 us |

Peak Python allocations for preparing a nine-line scan (6,000 payload
bytes per line) fell from 219,008 to 56,448 bytes. The 128-event batch
was essentially unchanged. The portable overlay targets baseline x86-64;
these host timings do not certify other machines.

## 2. Run the offline example

From the checkout root, with no model credentials required:

```sh
.venv/bin/python visualbench/run.py
```

The runner creates a temporary home and workspace, writes `release.txt`
with two lines (`channel=canary` and `build=417`), and starts a scripted
OpenAI-compatible provider bound to a random port on 127.0.0.1.
It runs this command through each entry point in its isolated environment:

```sh
./jojo --ignore-rules -m jojo-fixture -t file --usage-file usage.json \
  -z 'Read release.txt. Which channel and build are listed?'
```

The example command above **requires the runner's fixture**. The first
stream requests `read_file`. The second response is sent only if the real
Hermes runtime returns both lines under the expected tool-call ID. The CLI
must print:

```text
Channel: canary. Build: 417.
```

The runner compares stdout, stderr, exit status, and the complete usage
report except the unique session ID. Two calls and 80 input / 20 output
tokens come from synthetic usage fields, not a model speed or cost measurement.
The desktop and mobile images render the saved results, not live TUI captures.

## 3. Use your own provider

Use a trusted workspace and your usual Hermes profile. Provider calls may be
billable. Run `./jojo` interactively and ask it to read a file you choose.
For automation, `-z` bypasses approval prompts; do not feed it untrusted
prompts or enable broad toolsets unnecessarily.

## Reproduce the independent comparison

For a separate baseline, check out the pinned upstream revision and build
its own environment, then pass that directory to the runner:

```sh
git worktree add --detach ../jojo-reference a3c846e88d970f95681a106d940b61f36d0730fe
(cd ../jojo-reference && python3.14 -m pm.build_env --source . --out .venv \
  --python "$(command -v python3.14)" --group dev --group test)
.venv/bin/python visualbench/run.py --upstream-dir ../jojo-reference
```

The separate checkout comparison excludes `--version`, which embeds the
checkout path and revision. In the same checkout the runner compares it too.
To re-render the images, use Node with Playwright available and
`CHROME_BIN=/path/to/chrome node visualbench/capture.cjs`. Rendering blocks
network requests and checks for horizontal overflow at 1120px and 390px.

The checks cover these cases, not every Hermes command, provider, operating
system or configuration. The upstream `hermes` launcher is byte-identical;
the Jojo wrapper and optional native libraries are additional files.

## Native CPU benchmarks

[Raw timings and peak allocations](native-cpu.json) · [Reproduction](../JOJO.md#offline-cpu-tuning)

Example on a shared Xeon E5-2697 v4 host, CPython 3.14 and Mojo
1.1.0.dev2026081105. Each cell is the median of nine timed batches per
case, including the Python bridge. Both versions were compiled for the same
host; the selected SSE width was 16 bytes and the catalog kept its default.

| Isolated operation | v0.1.0 | Tuned | Ratio |
|---|---:|---:|---:|
| Turn transition lookup | 1.76 us | 0.39 us | 4.5x |
| Full overlap, 24,576 ASCII characters | 239.91 us | 7.80 us | 30.7x |
| Full overlap, 12,288 Unicode characters | 121.68 us | 20.66 us | 5.9x |
| SSE, 16 KiB payload | 35.46 us | 7.74 us | 4.6x |
| Catalog word normalization, prose | 35.25 us | 20.76 us | 1.7x |
| HTTP 413 budget, 4,096 image lengths | 1,529.32 us | 176.31 us | 8.7x |
| HTTP 413 budget, one image | 8.66 us | 9.18 us | 0.94x |

Single-image budgeting was slightly slower in this run and faster in another;
do not assume a benefit on tiny inputs. The long SSE case reduced the peak
traced allocation from 181,527 to 17,777 bytes. Tracing was separate from
timing and covers Python allocations, not process RSS. These results do not
predict end-to-end agent latency or GPU throughput. The runtime uses CPU
kernels for these small host-resident operations; there is no CUDA dependency.
