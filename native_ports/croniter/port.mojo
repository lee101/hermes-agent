def _is_successor(
    date_us: Int, date_offset_us: Int,
    previous_us: Int, previous_offset_us: Int,
    is_prev: Bool,
) -> Bool:
    var date_utc = date_us - date_offset_us
    var previous_utc = previous_us - previous_offset_us
    if is_prev:
        return date_utc < previous_utc
    return date_utc > previous_utc
