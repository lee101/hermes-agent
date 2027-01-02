"""Read-only Linux Jojo commands. Explicit homes are pinned; never invoke Hermes."""
from replay import replay
from request import request
from std.ffi import external_call
from std.os import getenv
from std.pathlib import Path
from std.sys import argv, stderr


def checked_directory(path: String) raises -> String:
    if (
        not path.startswith("/") or path.endswith("/") or "//" in path
        or "/../" in path + "/" or "/./" in path + "/"
    ):
        raise Error("expected a normalized absolute home directory")
    return path


def valid_profile(name: String) -> Bool:
    if name.byte_length() == 0 or name.byte_length() > 64:
        return False
    for i in range(name.byte_length()):
        var b = name.as_bytes()[i]
        if (b >= 97 and b <= 122) or (b >= 48 and b <= 57):
            continue
        if i == 0 or (b != 45 and b != 95):
            return False
    return not (
        name == "hermes" or name == "test" or name == "tmp"
        or name == "root" or name == "sudo"
    )


def resolve_home(home: String) raises -> String:
    var override = String(getenv("HERMES_HOME")).strip()
    if override.byte_length() > 0:
        return checked_directory(String(override))
    var suffix = String(getenv("HERMES_DATA_DIR_SUFFIX"))
    if "/" in suffix:
        raise Error("invalid data directory suffix")
    var root = checked_directory(home) + "/.hermes" + suffix
    var selector = root + "/active_profile"
    if not Path(selector).exists():
        return root
    if not Path(selector).is_file():
        raise Error("expected a regular active_profile file")
    with open(selector, "r") as f:
        var raw = f.read_bytes(4097)
        if len(raw) > 4096:
            raise Error("active_profile exceeds 4096 bytes")
        var bom = len(raw) >= 3 and raw[0] == 239 and raw[1] == 187 and raw[2] == 191
        var text = String(from_utf8_lossy=raw^)
        var name = text[byte=(3 if bom else 0):].strip().lower()
        if name.byte_length() == 0 or name == "default":
            return root
        if not valid_profile(name):
            raise Error("invalid or reserved saved profile name")
        var profiles = root + "/profiles/"
        var selected = profiles + name
        if Path(selected).is_dir() and not Path(profiles + ".deleted/" + name).exists():
            # Match Hermes' identity gate without reading any credential or config contents.
            comptime markers = ("config.yaml", ".env", "SOUL.md", "profile.yaml", "auth.json", "state.db")
            comptime for i in range(len(markers)):
                if Path(selected + "/" + markers[i]).is_file():
                    return selected
        raise Error("saved profile is missing, deleted, or lacks identity")


def tail(path: String, n: Int) raises -> String:
    with open(path, "r") as f:
        var size = Int(f.seek(0, 2))
        if size == 0:
            return ""
        var large = size > 1_048_576
        var start = 0
        if large:
            # Match Hermes' chunk boundary, even for sparse/blank records.
            start = size
            var chunk = 8192
            var breaks = 0
            while start > 0 and breaks <= n:
                var count = min(start, chunk)
                start -= count
                if size - start > 16 * 1024 * 1024:
                    raise Error("native tail exceeds 16 MiB")
                _ = f.seek(start)
                var block = f.read_bytes(count)
                if len(block) != count:
                    raise Error("log changed while reading")
                for b in block:
                    if b == 10:
                        breaks += 1
                chunk = min(chunk * 2, 65536)
        _ = f.seek(start)
        var raw = f.read_bytes(size - start)
        if len(raw) != size - start:
            raise Error("log changed while reading")
        var bom = len(raw) >= 3 and raw[0] == 239 and raw[1] == 187 and raw[2] == 191
        var text = String(from_utf8_lossy=raw^)
        if not large:
            if bom:
                var stripped = String(text[byte=3:])
                text = stripped^
            text = text.replace("\r\n", "\n").replace("\r", "\n")

        var data = text.as_bytes()
        var end = len(data)
        var kept = 0
        var offsets = List[Int]()
        while end > 0 and kept < n:
            var i = end - 1
            if data[i] == 10:
                i -= 1
            var blank = True
            while i >= 0 and data[i] != 10:
                if data[i] != 32 and (data[i] < 9 or data[i] > 13):
                    blank = False
                i -= 1
            if not large:
                kept += 1
            elif not blank:
                offsets.append(i + 1)
                offsets.append(end)
                kept += 1
            end = i + 1
        if not large:
            return String(text[byte=end:])
        var result = String()
        for k in range(kept - 1, -1, -1):
            var stop = offsets[k * 2 + 1]
            result += text[byte=offsets[k * 2]:stop]
            if data[stop - 1] != 10:
                result += "\n"
        return result^


def run() raises -> Int:
    var args = argv()
    if len(args) >= 2 and args[1] == "request":
        try:
            print(request(), end="")
            return 0
        except e:
            print("jojo-native request:", e, file=stderr)
            return 2
    if len(args) >= 2 and args[1] == "replay":
        try:
            print(replay())
            return 0
        except e:
            print("jojo-native replay:", e, file=stderr)
            return 2
    var usage = "usage: jojo-native logs [agent|errors|gateway|gui|desktop|mcp] [-n N] | replay [--http] [--completion | --finish-reason REASON [--retry | --retry-headers FILE]] FILE... | request [--messages] [--model-overrides FILE] HOST PORT PATH MODEL (MESSAGE | ROLE TEXT ...) [--after-rejection FILE]"
    if len(args) < 2 or args[1] != "logs":
        raise Error(usage)
    var name = String("agent")
    var n = 50
    var i = 2
    var named = False
    while i < len(args):
        if args[i] == "-n" or args[i] == "--lines":
            i += 1
            if i == len(args) or args[i].byte_length() == 0:
                raise Error(usage)
            n = 0
            for b in args[i].as_bytes():
                if b < 48 or b > 57:
                    raise Error(usage)
                n = n * 10 + Int(b) - 48
                if n > 10000:
                    raise Error("native line limit is 10000")
            if n == 0:
                raise Error("expected a positive line count")
        elif not named and (
            args[i] == "agent" or args[i] == "errors" or args[i] == "gateway"
            or args[i] == "gui" or args[i] == "desktop" or args[i] == "mcp"
        ):
            named = True
            name = args[i]
        else:
            raise Error(usage)
        i += 1
    var home = String(getenv("HOME"))
    var root: String
    try:
        root = resolve_home(home)
    except e:
        print("Error:", e, file=stderr)
        return 1
    var label = root
    if home.startswith("/") and root.startswith(home + "/"):
        label = "~" + root[byte=home.byte_length():]
    elif home == root:
        label = "~/."
    var suffix = "/logs/" + (String("mcp-stderr") if name == "mcp" else name) + ".log"
    var path = root + suffix
    if not Path(path).exists():
        print("Log file not found: ", path, sep="")
        print("(Logs are created when Hermes runs — try 'hermes chat' first)")
        return 1
    if not Path(path).is_file():
        raise Error("expected a regular log file")
    var content = tail(path, n)
    print("--- ", label, suffix, " (last ", n, ") ---", sep="")
    print(content, end="")
    return 0


def main():
    try:
        var status = run()
        if status != 0:
            external_call["exit", NoneType](Int32(status))
    except e:
        print("jojo-native:", e)
        external_call["exit", NoneType](Int32(2))
