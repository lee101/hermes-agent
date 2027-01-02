# pop_addr_infos_interleave

Standalone Mojo 1.2 dev conversion of the family-list retention logic from `aiohappyeyeballs/utils.py`, function `pop_addr_infos_interleave`, based on the supplied Python source.

## Scope

The Mojo function mutates a `List[Int]` of address-family IDs. It removes the first `interleave` occurrences of each distinct family and preserves the original order of the remaining IDs. The default is 1, corresponding to Python `None`. Zero and negative values retain every entry.

Only the family projection is represented. Full address-info tuples, payload identity, socket operations, DNS resolution, connection scheduling, and package integration are outside scope. Inputs must fit Mojo `Int`.

## Build and check

```sh
mojo build driver.mojo -o driver
python -B check.py ./driver
```

The driver accepts `None` or an integer followed by zero or more integer family IDs. It prints one retained ID per line, with empty output for an empty result.

```sh
./driver None 2 10 2 10 2
```

Expected output is `2`, `10`, and `2` on separate lines.

The checker uses the installed `aiohappyeyeballs.utils.pop_addr_infos_interleave` as its reference and compares the compiled driver's output against the retained family sequence across 64 cases. It requires no network access or temporary files.

Checked against aiohappyeyeballs 2.7.1. See ../notices/aiohappyeyeballs/ for upstream terms. Standalone only.
