# croniter `_is_successor` standalone Mojo port

Provenance is the supplied Python implementation in `croniter/croniter.py`, function `_is_successor`. The conversion targets Mojo 1.2 dev and covers only strict UTC ordering of offset-aware datetimes.

## Input contract

`_is_successor(date_us, date_offset_us, previous_us, previous_offset_us, is_prev)` accepts local wall-clock microseconds since 0001-01-01 00:00:00 and signed UTC offsets in microseconds. Each offset is local time minus UTC at that particular instant. Use a 64-bit `Int` target. Inputs must represent valid Python aware datetimes whose UTC conversions are representable.

Subtracting each offset yields comparable UTC microseconds. Forward traversal requires strictly greater UTC time. Reverse traversal requires strictly smaller UTC time. Equal instants return false in both directions.

The caller supplies resolved offsets, including any daylight-saving or fold distinction. The port excludes timezone lookup, naive datetime handling, calendar parsing, invalid-input datetime exceptions, and cron scheduling.

## Build and check

```sh
mojo build driver.mojo -o driver
python check.py ./driver
```

The driver takes five decimal integers in the order above, with `0` for forward and `1` for reverse. It prints `1` for true or `0` for false.

The checker requires an installed Python `croniter` exposing `croniter.croniter._is_successor`. It compares both directions against that function using equal instants, microsecond differences, offset-induced ordering reversals, repeated wall times, fractional offsets, leap-day rollover, and datetime boundaries. It performs no network access or explicit file writes and disables Python bytecode caching.

Checked against croniter 6.2.4. See ../notices/croniter/ for upstream terms. Standalone only.
