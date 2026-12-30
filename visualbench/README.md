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

Expect five Mojo checks: turn graph and overlap, provider SSE, compaction
budgets, catalog, and catalog scoring. Status checks library availability,
not dispatch on every task. The help banner still says **hermes**.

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
