def usage_percent(used: Float64, total: Float64) -> Float64:
    if total == 0.0:
        return 0.0
    return (used / total) * 100.0
