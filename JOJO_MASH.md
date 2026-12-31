# Mash for the Jojo terminal

Optional on Linux x86-64, on the current `jojo` branch. Use a trusted
[Mash](https://github.com/lee101/mash) build with the session-v1 protocol
(cd8057c or later). From a Jojo checkout, with Pixi and GNU build tools:

```sh
git clone https://github.com/lee101/mash.git ../mash
(cd ../mash && pixi run build)
export JOJO_MASH="$(realpath ../mash/mash)"
./jojo
```

Set the variable in the **launch environment**, not from a tool call.
Use an absolute path to an executable outside untrusted worktrees; protect
it as you would the Bash executable. Unset it to restore stock behavior.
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
```

The fast path requires a ready snapshot, no stdin, and simple short
literal commands. Internal file operations, remote, hosted, delegated
snapshot chains, custom shell policies and background jobs don't use the
native branch. Aliases, functions, pipefail and shell syntax can also
keep work in Bash. Unsupported plans return to **the same shell** before
any stage runs; failed commands aren't retried.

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
temporary fixtures. It compares output, cwd and pipeline statuses and
checks the native branch didn't republish the snapshot. Median milliseconds
on one shared host, 15 pairs, including the local wrapper and output handling:

| Command | Stock | Mash enabled |
| --- | ---: | ---: |
| `sed -n '1,4p' rows \| cut -d: -f3 \| tr a-z A-Z \| uniq` | 66.06 | 30.82 |
| `ls entries \| head -n 2 && pwd` | 72.26 | 33.95 |
| `grep missing rows \| wc -l` | 75.49 | 35.09 |

These are local backend measurements, not model, approval, cold-start
or end-to-end chat latency. Unsupported commands can pay an extra spawn.
