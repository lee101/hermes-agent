def normalize_file(file: String) -> String:
    """Remove exactly one leading slash or current-directory prefix."""
    if file.startswith("/"):
        return String(file[byte=1:])
    if file.startswith("./"):
        return String(file[byte=2:])
    return file
