# python-dotenv: variable tokenization and lookup precedence

Drafted from python-dotenv 1.2.4 `dotenv/variables.py` with py2mojo. Replaced
the regex iterator with a linear scan returning a list of UTF-8 byte ranges
in the input, not copied strings. For literals, read `[start:end]`. For
variables those bounds exclude the outer delimiters. A separator of -1
means no default; otherwise the name is `[start:separator]` and the default
is `[separator+2:end]`, possibly empty. No file loading or environment
access in Mojo. The [optional Jojo adapter](../README.md)
uses the same scanner for expansion and external reads. Its length-delimited
ABI supports embedded NUL; the argv driver cannot carry NUL.

With Mojo 1.2.0.dev2026100505 on PATH, from this directory:

```sh
mojo build driver.mojo -o /tmp/dotenv-driver
../../.venv/bin/python check.py /tmp/dotenv-driver
```

## Lookup plan

Build `port.mojo` as `variables_v1.so` to enable both scanning and
`jojo_dotenv_lookup_v1` for new processes in this trusted checkout.
From Jojo with the pinned compiler:

```sh
python3 ../monitoring/run_agent.py timeout 90 mojo build --emit shared-lib native_ports/python-dotenv/port.mojo -o hermes_cli/jojo_dotenv/variables_v1.so.new &&
  mv hermes_cli/jojo_dotenv/variables_v1.so.new hermes_cli/jojo_dotenv/variables_v1.so
```

The py2mojo draft of Hermes `resolve_dotenv_assignments` still used
Python mapping unpacking, a nested expansion function and a callable
predicate. Instead, the adapter snapshots only referenced candidates
from explicit dictionaries. The Mojo planner receives scan rows, two
presence bits per token and an override flag, **not** the lookup values.
It selects earlier assignments or lookup entries on collisions, and
rewrites misses to a default or empty literal range. Python materializes
the result, including converting a present None to empty. Empty values
do not select defaults. The original template still goes to the scanner.

## Ordered references

The same build exports `jojo_dotenv_order_v1`. With a plain list of
assignments, a plain lookup dict and no live environment, the adapter
numbers names in first-seen order. Bare names reserve their position but
emit no write. Reads precede each write, so a self-reference reads the
previous definition, not itself. Mojo links each read to its last write
and reports the prior slot to release and final winners. The order ABI
sees only integers. Python still decodes names, stores expansion strings,
reads the explicit lookup dict and materializes the result.

Above 8,192 assignments, 262,144 aggregate value characters or 65,536
read/write events, or if the scanner or order plan rejects the document,
use the incremental resolver. Live environments always use that resolver:
the live predicate may mutate the environment between expansions.
Incremental resolution can still use native per-value scanning and lookup.
Older libraries without the new symbol continue to work. Remove
variables_v1.so and restart to disable all three stages.

## File bindings (independent of interpolation)

Started from py2mojo `--function parse_binding` on 1.2.4. The draft depended
on Python Reader, regexes and Binding objects. The Mojo scanner replaces
those reads with indexed code points, unescapes a private scratch copy,
and returns offsets, line numbers and error flags. The adapter keeps the
original text intact. See `../notices/python-dotenv/LICENSE`.

From the trusted Jojo root on Linux with the same pinned compiler, opt in
for new processes in this checkout. Bind the compiler's local switch table
at link time with `-Bsymbolic`:

```sh
python3 ../monitoring/run_agent.py timeout 90 mojo build --emit shared-lib -Xlinker -Bsymbolic native_ports/python-dotenv/bindings.mojo -o hermes_cli/jojo_dotenv/bindings_v1.so.new &&
  mv hermes_cli/jojo_dotenv/bindings_v1.so.new hermes_cli/jojo_dotenv/bindings_v1.so
python3 ../monitoring/run_agent.py timeout 45 .venv/bin/python -I native_ports/python-dotenv/check_bindings.py
```

Remove bindings_v1.so and restart to disable. Other python-dotenv versions,
missing libraries, surrogate text, over 262,144 characters, over 8,192
records or exhausted quote-scan budget use Python for the entire document.
Syntax errors normally produce native error records, not a fallback.
