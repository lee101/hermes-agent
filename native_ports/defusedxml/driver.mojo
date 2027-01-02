from std.sys import argv
from port import check_xml_safety


def main():
    var args = argv()
    var i = 1
    while i + 3 < len(args):
        var forbid_dtd = args[i] == "1"
        var forbid_entities = args[i + 1] == "1"
        var forbid_external = args[i + 2] == "1"
        var xml = args[i + 3]
        print(check_xml_safety(xml, forbid_dtd, forbid_entities, forbid_external))
        i += 4
