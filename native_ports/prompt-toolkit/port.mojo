def is_dumb_terminal(term: String) -> Bool:
    var n = term.byte_length()
    # The Kelvin sign also lowercases to k in Python (three UTF-8 bytes).
    if n != 4 and n != 7 and n != 9:
        return False
    var lower = term.lower()
    return lower == "dumb" or lower == "unknown" or lower == "unKnown"
