"""Native Mojo POSIX executable lookup matching ptyprocess.util.which."""
from std.ffi import external_call
from std.pathlib import Path


def _is_exec_file(path: String) -> Bool:
    if not Path(path).is_file():
        return False
    var cpath = path + "\0"
    # X_OK = 1 on Linux/POSIX
    return external_call["access", Int32](cpath.as_bytes().unsafe_ptr(), Int32(1)) == 0


def which(cmd: String, path_env: String) -> String:
    """Resolve an executable name along colon-separated PATH entries."""
    if cmd.byte_length() == 0:
        return ""
    if "/" in cmd:
        return cmd if _is_exec_file(cmd) else ""
    if path_env.byte_length() == 0:
        return ""
    for raw_dir in path_env.split(":"):
        var d = String(raw_dir)
        if d.byte_length() == 0:
            d = "."
        var candidate = (d + cmd) if d.endswith("/") else (d + "/" + cmd)
        if _is_exec_file(candidate):
            return candidate^
    return ""
