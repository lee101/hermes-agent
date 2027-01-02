def _check_parse_mode(parse_mode: String) -> Bool:
    return parse_mode == "auto" or parse_mode == "fast" or parse_mode == "ocr"
