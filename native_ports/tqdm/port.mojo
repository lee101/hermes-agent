def _is_ascii(s: String) -> Bool:
    # tqdm accepts all Latin-1. U+0100 is the first UTF-8 lead byte >= C4.
    for byte in s.as_bytes():
        if byte >= 196:
            return False
    return True
