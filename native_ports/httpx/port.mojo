def normalize_path(path: String) -> String:
    if "." not in path:
        return path
    var segments = path.split("/")
    var kept = List[Int](capacity=len(segments))
    for i in range(len(segments)):
        if segments[i] == ".":
            continue
        if segments[i] == "..":
            # HTTPX never pops the sole leading empty segment.
            if len(kept) > 1 or (
                len(kept) == 1 and segments[kept[0]].byte_length() > 0
            ):
                _ = kept.pop()
        else:
            kept.append(i)
    if len(kept) == len(segments):
        return path
    var result = String()
    for i in range(len(kept)):
        if i > 0:
            result += "/"
        result += segments[kept[i]]
    return result^
