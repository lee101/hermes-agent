def _remove_path_dot_segments(path: String) -> String:
    """Collapse literal dot segments while preserving significant empty ones."""
    var segments = path.split("/")
    var kept = List[Int](capacity=len(segments))
    for i in range(len(segments)):
        if segments[i] == ".":
            continue
        if segments[i] == "..":
            if len(kept) > 0:
                _ = kept.pop()
        else:
            kept.append(i)

    var result = String()
    if path.startswith("/") and len(kept) > 0 and segments[kept[0]].byte_length() > 0:
        result += "/"
    for i in range(len(kept)):
        if i > 0:
            result += "/"
        result += segments[kept[i]]
    if (path.endswith("/.") or path.endswith("/..")) and (
        len(kept) > 0 or path.startswith("/")
    ):
        result += "/"
    return result^
