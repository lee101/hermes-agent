from std.sys import argv
from port import escape


def render(text: String) raises -> String:
    var n = text.byte_length()
    if not n:
        return ""
    var buf = List[UInt8](length=2 * n, fill=0)
    var size = escape(Int(text.as_bytes().unsafe_ptr()), n, Int(buf.unsafe_ptr()), len(buf))
    if size < 0:
        raise Error("markup input outside supported range")
    buf.resize(size, 0)
    return String(from_utf8=buf^)


def main() raises:
    var args = argv()
    for i in range(1, len(args)):
        print(render(args[i]))
