def _literal_type_check(tag: String) -> Bool:
    return (
        tag == "int"
        or tag == "bytes"
        or tag == "str"
        or tag == "bool"
        or tag == "Enum"
        or tag == "None"
        or tag == "NoneType"
    )
