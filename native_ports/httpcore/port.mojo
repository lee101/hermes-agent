def ascii_header(value: String) -> Bool:
    for byte in value.as_bytes():
        if byte > 127:
            return False
    return True
