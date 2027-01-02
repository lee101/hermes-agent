"""Native Mojo SVG dimension extractor matching resvg_py PNG IHDR output dimensions."""


def _attr_value(tag: String, attr: String) -> String:
    var needle_dq = attr + '="'
    var idx = tag.find(needle_dq)
    if idx >= 0:
        var start = idx + needle_dq.byte_length()
        var end = tag.find('"', start)
        if end > start:
            return String(tag[byte=start:end])
    var needle_sq = attr + "='"
    idx = tag.find(needle_sq)
    if idx >= 0:
        var start = idx + needle_sq.byte_length()
        var end = tag.find("'", start)
        if end > start:
            return String(tag[byte=start:end])
    return ""


def _parse_px(raw: String) raises -> Int:
    var s = String(raw.strip())
    if s.endswith("px"):
        var trimmed = String(s[byte=0:s.byte_length() - 2])
        s = String(trimmed.strip())
    if s.byte_length() == 0:
        raise Error("empty dimension")
    var val = Int(Float64(s) + 0.5)
    if val <= 0:
        raise Error("non-positive dimension")
    return val


def svg_dimensions(svg: String) raises -> Tuple[Int, Int]:
    """Extract rendered pixel (width, height) from root <svg> element."""
    var start = svg.find("<svg")
    if start < 0:
        raise Error("missing <svg> root")
    var end = svg.find(">", start)
    if end < 0:
        raise Error("unclosed <svg> tag")
    var tag = String(svg[byte=start:end + 1])
    var w_str = _attr_value(tag, "width")
    var h_str = _attr_value(tag, "height")
    if w_str.byte_length() > 0 and h_str.byte_length() > 0:
        return (_parse_px(w_str), _parse_px(h_str))
    var vb = _attr_value(tag, "viewBox")
    if vb.byte_length() > 0:
        var parts = List[String]()
        for tok in vb.replace(",", " ").split(" "):
            var t = String(tok.strip())
            if t.byte_length() > 0:
                parts.append(t^)
        if len(parts) == 4:
            return (_parse_px(parts[2]), _parse_px(parts[3]))
    raise Error("missing SVG dimensions")
