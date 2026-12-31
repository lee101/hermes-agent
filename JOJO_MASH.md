# Mash for the Jojo terminal

Optional on Linux x86-64, on the current `jojo` branch. Use a trusted
[Mash](https://github.com/lee101/mash) build with the session-v1 protocol
(use `f6bfe23` or later for all examples and checks below). From a Jojo
checkout, with Pixi and GNU build tools:

```sh
git clone https://github.com/lee101/mash.git ../mash
(cd ../mash && pixi run build)
export JOJO_MASH="$(realpath ../mash/mash)"
./jojo --jojo-status
./jojo
```

Set the variable in the **launch environment**, not from a tool call.
Use an absolute path to an executable outside untrusted worktrees; protect
it as you would the Bash executable. Status checks the path without running
the binary. Look for `Jojo local terminal: Mash configured + Bash fallback`.
Run the visualbench below to verify actual execution. Unset `JOJO_MASH` and
restart to restore stock behavior.
This is separate from `JOJO_MOJO` for Python calculations. No model,
tool schema, shell replacement, extra server or GPU is required.

## Scope

After the ordinary terminal approvals and command preparation, eligible
local foreground calls can use one native process for an entire read-only
pipeline. The existing supervised shell restores session state and enters
the working directory. A successful native plan can't change the shell, so
it reports pipeline statuses and cwd without rewriting the snapshot.
For scheduling priority Jojo classifies the submitted job rather than
scanning the generated wrapper. Normal deadlines, capture limits, secret
descriptor closure and process ownership still apply.

Try asking Jojo to run these from this checkout:

```sh
sed -n '1,20p' JOJO.md | head -5
ls -A | head -n 10 && pwd
grep -F 'Mojo' JOJO.md | wc -l
awk '{print $1}' JOJO.md | sort -u | head -10
test -s JOJO.md && sed -n '1p;3,6p' JOJO.md
rg -n '^# |^## ' JOJO.md | head -8
wc -l < JOJO.md
seq 100000 | tail -5
```

### What falls back?

Jojo considers all 24 [Mash command names](https://github.com/lee101/mash#native-subset)
in literal, single-line expressions up to 4,096 characters. Quoted pipes,
semicolons and AWK field references are not shell operators. Chains of
shell builtins alone stay in Bash.

1. **Direct Bash:** missing, relative or non-executable Mash path, caller
   stdin, shell expansions, globbing, output redirection, multiline scripts,
   unknown commands, aliases/functions overriding a stage, or shell options
   such as `pipefail`, `errexit` and POSIX mode. Internal file operations,
   remote, hosted, delegated snapshot chains, custom shell policies and
   background jobs keep their existing backends.
2. **Planning miss:** Mash rejects an unsupported option or expression such
   as `echo once; sort -n rows` with session status 125 **before any stage
   runs**. The existing shell executes the entire original command once,
   with its working directory, exports and functions intact.
3. **Execution failure:** no retry. A no-match `grep`, read error or crashed
   process is not a planning miss. Even status 126 or 127 is not safe to
   replay. Use only a compatible session-v1 executable.

Mash implements a subset, not full Bash parity. It uses C ordering,
ASCII case folding and UTF-8 text. Native stages don't resolve PATH
overrides, consult individual tool configs, or simulate SIGPIPE.
Use stock Bash when those distinctions matter. This is not a sandbox.

## Checks and timings

```sh
JOJO_TEST_MASH="$JOJO_MASH" scripts/run_tests.sh -j 1 tests/terminal_backends/test_jojo_mash.py
.venv/bin/python -m visualbench.mash "$JOJO_MASH" --runs 15
```

The benchmark alternates both settings on a warmed local session with
temporary fixtures. It compares output, exit status, cwd and pipeline
statuses and checks snapshot replacement for ten native and five Bash
fallback cases. Selected medians in milliseconds on one shared host,
15 pairs, including the local wrapper and output handling:

| Command | Stock | Mash enabled |
| --- | ---: | ---: |
| `sed -n '1,4p' rows \| cut -d: -f3 \| tr a-z A-Z \| uniq` | 75.75 | 35.54 |
| `ls entries \| head -n 2 && pwd` | 72.79 | 34.11 |
| `grep missing rows \| wc -l` | 65.85 | 33.62 |
| `awk -F: '{print $3}' rows \| sort -u` | 71.61 | 34.01 |
| `seq 100000 \| tail -5` | 75.10 | 33.96 |

These are local backend measurements, not model, approval, cold-start
or end-to-end chat latency. Unsupported commands can pay an extra spawn.
