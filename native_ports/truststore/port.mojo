"""Native Mojo OpenSSL hashed-cert filename matcher matching truststore._openssl."""


def is_hashed_cert_filename(name: String) -> Bool:
    """Match ^[0-9a-fA-F]{8}\\.[0-9]$ per truststore._openssl._HASHED_CERT_FILENAME_RE."""
    var b = name.as_bytes()
    if len(b) != 10:
        return False
    for i in range(8):
        var c = Int(b[i])
        if not ((48 <= c <= 57) or (65 <= c <= 70) or (97 <= c <= 102)):
            return False
    if b[8] != 46:  # '.'
        return False
    return 48 <= Int(b[9]) <= 57
