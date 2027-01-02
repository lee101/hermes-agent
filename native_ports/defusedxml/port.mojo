"""Native Mojo defusedxml DTD/Entity/ExternalReference security scanner."""


def _startswith_at(data: Span[UInt8, _], pos: Int, needle: String) -> Bool:
    var nb = needle.as_bytes()
    if pos + len(nb) > len(data):
        return False
    for i in range(len(nb)):
        if data[pos + i] != nb[i]:
            return False
    return True


def _is_ws(b: UInt8) -> Bool:
    return b == 32 or b == 9 or b == 10 or b == 13


def check_xml_safety(
    xml: String,
    forbid_dtd: Bool = False,
    forbid_entities: Bool = True,
    forbid_external: Bool = True,
) -> String:
    """Return 'ok', 'DTDForbidden', 'EntitiesForbidden', or 'ExternalReferenceForbidden'."""
    var data = xml.as_bytes()
    var n = len(data)
    var external_entities = List[String]()
    var i = 0
    while i < n:
        if data[i] != 60:  # '<'
            if forbid_external and data[i] == 38 and len(external_entities) > 0:  # '&'
                var semi = i + 1
                while semi < n and data[semi] != 59 and not _is_ws(data[semi]):
                    semi += 1
                if semi < n and data[semi] == 59:
                    var ref_name = String(xml[byte=i + 1:semi])
                    for ename in external_entities:
                        if ename == ref_name:
                            return "ExternalReferenceForbidden"
            i += 1
            continue
        if _startswith_at(data, i, "<!--"):
            i += 4
            while i + 2 < n and not (data[i] == 45 and data[i + 1] == 45 and data[i + 2] == 62):
                i += 1
            i += 3
            continue
        if _startswith_at(data, i, "<![CDATA["):
            i += 9
            while i + 2 < n and not (data[i] == 93 and data[i + 1] == 93 and data[i + 2] == 62):
                i += 1
            i += 3
            continue
        if _startswith_at(data, i, "<!DOCTYPE"):
            if forbid_dtd:
                return "DTDForbidden"
            var depth = 0
            var j = i + 9
            var quote: UInt8 = 0
            while j < n:
                var b = data[j]
                if quote != 0:
                    if b == quote:
                        quote = 0
                    j += 1
                    continue
                if b == 34 or b == 39:
                    quote = b
                    j += 1
                    continue
                if b == 91:  # '['
                    depth += 1
                    j += 1
                    continue
                if b == 93 and depth > 0:  # ']'
                    depth -= 1
                    j += 1
                    continue
                if depth > 0 and _startswith_at(data, j, "<!ENTITY"):
                    if forbid_entities:
                        return "EntitiesForbidden"
                    # Parse entity name and check if SYSTEM/PUBLIC
                    var k = j + 8
                    while k < n and _is_ws(data[k]):
                        k += 1
                    var name_start = k
                    while k < n and not _is_ws(data[k]) and data[k] != 62:
                        k += 1
                    var ent_name = String(xml[byte=name_start:k])
                    var decl_end = k
                    while decl_end < n and data[decl_end] != 62:
                        decl_end += 1
                    var decl_rest = String(xml[byte=k:decl_end])
                    if "SYSTEM" in decl_rest or "PUBLIC" in decl_rest:
                        external_entities.append(ent_name^)
                    j = decl_end + 1
                    continue
                if b == 62 and depth == 0:
                    i = j + 1
                    break
                j += 1
            if j >= n:
                break
            continue
        i += 1
    return "ok"
