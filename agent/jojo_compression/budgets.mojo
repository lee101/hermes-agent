"""Jojo's compaction trigger, tail reserve, and HTTP 413 image budgets."""


@export("jojo_threshold_v1")
def threshold(effective: Int, ratio: Float64, floor_tokens: Int, cap_ratio: Float64) abi("C") -> Int:
    if effective <= 1:
        return 1
    var pct = Int(Float64(effective) * ratio)
    var cap = Int(Float64(effective) * cap_ratio)
    var result = max(pct, floor_tokens)
    if result > pct and result > cap:
        result = max(pct, cap)
    if result >= effective:
        return max(1, min(cap, effective - 1))
    return result


@export("jojo_tail_budget_v1")
def tail_budget(
    window: Int, trigger: Int, floor_tokens: Int, cap: Int, summary_min: Int
) abi("C") -> Int:
    if window <= 0:
        return floor_tokens
    var term = min(cap, Int(Float64(window) * 0.025))
    if trigger <= 0:
        return max(floor_tokens, term)
    var half = trigger // 2
    if trigger > summary_min:
        term = min(term, half)
    return max(min(floor_tokens, half), term)


@export("jojo_image_target_v1")
def image_target(
    addr: Int, count: Int, body: Int, limit: Int, aggressive: Int,
    meaningful: Int, floor_bytes: Int, default_total: Int, aggressive_total: Int, max_image: Int
) abi("C") -> Int:
    # Sorted data URL lengths, never image bytes. Zero means leave the images alone.
    if addr == 0 or count < 1:
        return -1
    var lengths = Pointer[Int, MutAnyOrigin](unsafe_from_address=addr)
    var total = 0
    for i in range(count):
        total += lengths[unsafe_offset=i]
    var crosses = limit > 0 and body - total < limit and limit <= body
    if not crosses and (
        total < meaningful or (total < 1048576 and Float64(total) < Float64(body) * 0.15)
    ):
        return 0

    var lowest = floor_bytes
    var budget = min(default_total, Int(Float64(total) * 0.45))
    if aggressive != 0:
        budget = min(aggressive_total, Int(Float64(total) * 0.40))
    if limit > 0:
        var other = max(0, body - total)
        var safe = Int(Float64(limit) * 0.70)
        if other >= limit and total < safe:
            return 0
        if aggressive == 0:
            var room = safe - other
            if other >= safe:
                room = Int(Float64(limit - other) * 0.85)
            if crosses and room > 0:
                lowest = min(floor_bytes, max(16384, room // count))
            budget = min(max(lowest * count, room), Int(Float64(total) * 0.65))
        elif crosses and limit > other:
            var room = Int(Float64(limit - other) * 0.60)
            lowest = min(floor_bytes, max(16384, room // count))

    for i in range(count):
        var share = budget // (count - i)
        var size = lengths[unsafe_offset=i]
        if size > share:
            var target = max(lowest, min(max_image, share))
            return target if lengths[unsafe_offset=count - 1] > target else 0
        budget -= size
    return 0
