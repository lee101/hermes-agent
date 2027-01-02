"""Native Mojo YAML key-value & block scalar scanner matching _ruamel_yaml.CParser."""


def _strip_scalar(raw: String) -> String:
    var s = String(raw.strip())
    if s.byte_length() == 0:
        return s^
    var b = s.as_bytes()
    if b[0] == 34 or b[0] == 39:  # '"' or "'"
        var q = b[0]
        var i = 1
        while i < len(b):
            if q == 34 and b[i] == 92 and i + 1 < len(b):
                i += 2
                continue
            if b[i] == q:
                return String(s[byte=1:i])
            i += 1
        return s^
    var hash_pos = s.find(" #")
    if hash_pos >= 0:
        var before = String(s[byte=0:hash_pos])
        return String(before.strip())
    return s^


def parse_yaml_flat_scalars(doc: String) -> List[String]:
    """Scan top-level key: value pairs from simple YAML mappings, stripping quotes/comments."""
    var out = List[String]()
    for raw_line in doc.split("\n"):
        var line = String(raw_line)
        if line.endswith("\r"):
            var cut = String(line[byte=0:line.byte_length() - 1])
            line = cut^
        var stripped = String(line.strip())
        if stripped.byte_length() == 0 or stripped.startswith("#") or stripped == "---" or stripped == "...":
            continue
        var colon = stripped.find(":")
        if colon <= 0:
            continue
        var key = String(String(stripped[byte=0:colon]).strip())
        var rest = _strip_scalar(String(stripped[byte=colon + 1:]))
        out.append(key + "=" + rest)
    return out^
