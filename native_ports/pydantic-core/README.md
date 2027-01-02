# _dict_not_none

Standalone Mojo 1.2 dev conversion of `_dict_not_none` from `pydantic-core`, `pydantic_core/core_schema.py`, based on the supplied Python source.

## Scope

Input is an ordered list of unique ASCII string keys paired with Mojo `Int` values or `None`. `Pair.is_none` represents absence. Its integer payload is ignored when true. The result retains every non-None pair in input order, including zero and negative integers.

The list represents Python keyword argument and dictionary iteration order. Duplicate keys, arbitrary Python objects, Unicode keys and integers outside the Mojo `Int` range are outside this subset. The command-line transport excludes embedded NUL bytes.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The checker requires an installed `pydantic-core` exposing `pydantic_core.core_schema._dict_not_none`. It compares the compiled driver's output byte-for-byte with the installed Python implementation.

The driver accepts alternating key and value arguments. Values are decimal integers or the literal `None`. Each retained pair is printed as its key byte length, raw key and decimal integer, each followed by a newline. The length makes empty keys and embedded newlines unambiguous.

Checked against pydantic-core 2.50.5. See ../notices/pydantic-core/ for upstream license information. Standalone only.
